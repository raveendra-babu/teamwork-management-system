from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import ProductionOutputLog, WorkOrder

ALLOWED_WO_TRANSITIONS = {
    WorkOrder.Status.PLANNED: {WorkOrder.Status.RELEASED, WorkOrder.Status.IN_PROGRESS, WorkOrder.Status.CANCELLED},
    WorkOrder.Status.RELEASED: {WorkOrder.Status.IN_PROGRESS, WorkOrder.Status.ON_HOLD, WorkOrder.Status.CANCELLED},
    WorkOrder.Status.IN_PROGRESS: {WorkOrder.Status.ON_HOLD, WorkOrder.Status.COMPLETED, WorkOrder.Status.CANCELLED},
    WorkOrder.Status.ON_HOLD: {WorkOrder.Status.IN_PROGRESS, WorkOrder.Status.CANCELLED},
    WorkOrder.Status.COMPLETED: set(),
    WorkOrder.Status.CANCELLED: set(),
}


@transaction.atomic
def transition_work_order_status(work_order, new_status):
    if new_status == work_order.status:
        return work_order
    allowed = ALLOWED_WO_TRANSITIONS.get(work_order.status, set())
    if new_status not in allowed:
        raise ValidationError(f'Cannot transition work order from {work_order.status} to {new_status}.')
    work_order.status = new_status
    now = timezone.now()
    if new_status == WorkOrder.Status.IN_PROGRESS and not work_order.actual_start:
        work_order.actual_start = now
    if new_status == WorkOrder.Status.COMPLETED and not work_order.actual_end:
        work_order.actual_end = now
    work_order.save(update_fields=['status', 'actual_start', 'actual_end', 'updated_at'])
    return work_order


@transaction.atomic
def log_production_output(work_order, validated_data, operator=None):
    log = ProductionOutputLog.objects.create(
        work_order=work_order,
        operator=operator,
        **validated_data,
    )
    work_order.actual_quantity += log.good_quantity
    work_order.scrap_quantity += log.defect_quantity
    if work_order.status in (WorkOrder.Status.PLANNED, WorkOrder.Status.RELEASED):
        work_order.status = WorkOrder.Status.IN_PROGRESS
        work_order.actual_start = work_order.actual_start or timezone.now()
    work_order.save(update_fields=['actual_quantity', 'scrap_quantity', 'status', 'actual_start', 'updated_at'])
    return log
