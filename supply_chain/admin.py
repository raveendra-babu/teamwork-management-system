from django.contrib import admin

from .models import InventoryItem, PurchaseOrder, PurchaseOrderItem, Shipment, Supplier


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'category', 'country', 'rating', 'status', 'is_iso_certified')
    list_filter = ('category', 'status', 'is_iso_certified')


@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):
    list_display = ('po_number', 'supplier', 'status', 'order_date', 'expected_delivery_date', 'total_amount')
    list_filter = ('status', 'currency')


@admin.register(PurchaseOrderItem)
class PurchaseOrderItemAdmin(admin.ModelAdmin):
    list_display = ('purchase_order', 'part_number', 'quantity_ordered', 'quantity_received', 'line_total')


@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = ('sku', 'name', 'facility', 'quantity_on_hand', 'quantity_reserved', 'reorder_level')
    list_filter = ('category', 'facility')


@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    list_display = ('tracking_number', 'direction', 'carrier', 'status', 'estimated_arrival')
    list_filter = ('direction', 'status', 'carrier')
