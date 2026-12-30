from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import RMARequest, RepairPartUsage, SparePart

ALLOWED_RMA_TRANSITIONS = {
    RMARequest.Status.REQUESTED: {RMARequest.Status.APPROVED, RMARequest.Status.REJECTED},
    RMARequest.Status.APPROVED: {RMARequest.Status.IN_TRANSIT, RMARequest.Status.RECEIVED, RMARequest.Status.REJECTED},
    RMARequest.Status.IN_TRANSIT: {RMARequest.Status.RECEIVED},
    RMARequest.Status.RECEIVED: {RMARequest.Status.DIAGNOSING, RMARequest.Status.REPLACED},
    RMARequest.Status.DIAGNOSING: {RMARequest.Status.REPAIRING, RMARequest.Status.REPLACED, RMARequest.Status.CLOSED},
    RMARequest.Status.REPAIRING: {RMARequest.Status.REPLACED, RMARequest.Status.CLOSED},
    RMARequest.Status.REPLACED: {RMARequest.Status.CLOSED},
    RMARequest.Status.CLOSED: set(),
    RMARequest.Status.REJECTED: set(),
}


@transaction.atomic
def transition_rma_status(rma, new_status, resolution_type=None):
    if new_status == rma.status:
        return rma
    allowed = ALLOWED_RMA_TRANSITIONS.get(rma.status, set())
    if new_status not in allowed:
        raise ValidationError(f'Cannot transition RMA from {rma.status} to {new_status}.')
    rma.status = new_status
    if resolution_type:
        rma.resolution_type = resolution_type
    if new_status in (RMARequest.Status.CLOSED, RMARequest.Status.REJECTED):
        rma.resolved_at = timezone.now()
    rma.save(update_fields=['status', 'resolution_type', 'resolved_at', 'updated_at'])
    return rma


@transaction.atomic
def consume_spare_part_for_repair(repair_case, spare_part, quantity):
    if quantity <= 0:
        raise ValidationError('Quantity must be greater than zero.')
    if spare_part.stock_quantity < quantity:
        raise ValidationError(
            f'Insufficient stock for {spare_part.part_number}: {spare_part.stock_quantity} available.'
        )
    spare_part.stock_quantity -= quantity
    if spare_part.stock_quantity == 0:
        spare_part.status = SparePart.Status.BACKORDER
    elif spare_part.stock_quantity <= spare_part.reorder_level:
        spare_part.status = SparePart.Status.LOW_STOCK
    spare_part.save(update_fields=['stock_quantity', 'status', 'updated_at'])

    usage = RepairPartUsage.objects.create(
        repair_case=repair_case,
        spare_part=spare_part,
        quantity=quantity,
        unit_cost_snapshot=spare_part.unit_price,
    )
    repair_case.repair_cost = (repair_case.repair_cost or Decimal('0.00')) + (
        spare_part.unit_price * Decimal(quantity)
    )
    repair_case.save(update_fields=['repair_cost', 'updated_at'])
    return usage
