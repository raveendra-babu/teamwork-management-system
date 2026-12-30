from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Sum
from django.utils import timezone

from .models import InventoryItem, PurchaseOrder


def recalculate_po_total(po):
    total = po.items.aggregate(total=Sum('line_total'))['total'] or Decimal('0.00')
    po.total_amount = total
    po.save(update_fields=['total_amount', 'updated_at'])
    return total


@transaction.atomic
def receive_po_item(po_item, quantity, inventory_sku=None):
    if quantity <= 0:
        raise ValidationError('Received quantity must be positive.')
    remaining = po_item.quantity_ordered - po_item.quantity_received
    if quantity > remaining:
        raise ValidationError(f'Cannot receive {quantity}; only {remaining} units remaining.')
    po_item.quantity_received += quantity
    po_item.save(update_fields=['quantity_received', 'updated_at'])

    if inventory_sku:
        inv = InventoryItem.objects.filter(sku=inventory_sku).first()
        if inv:
            inv.quantity_on_hand += quantity
            inv.last_restocked_at = timezone.now()
            inv.save(update_fields=['quantity_on_hand', 'last_restocked_at', 'updated_at'])

    po = po_item.purchase_order
    all_items = list(po.items.all())
    if all(i.quantity_received >= i.quantity_ordered for i in all_items):
        po.status = PurchaseOrder.Status.RECEIVED
        po.actual_delivery_date = timezone.now().date()
    elif any(i.quantity_received > 0 for i in all_items):
        po.status = PurchaseOrder.Status.PARTIALLY_RECEIVED
    po.save(update_fields=['status', 'actual_delivery_date', 'updated_at'])
    return po


@transaction.atomic
def adjust_inventory_stock(item, delta):
    new_qty = item.quantity_on_hand + delta
    if new_qty < 0:
        raise ValidationError('Stock adjustment would result in negative quantity on hand.')
    item.quantity_on_hand = new_qty
    if delta > 0:
        item.last_restocked_at = timezone.now()
    item.save(update_fields=['quantity_on_hand', 'last_restocked_at', 'updated_at'])
    return item
