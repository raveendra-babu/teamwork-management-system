from rest_framework import serializers

from common.utils import generate_code

from .models import InventoryItem, PurchaseOrder, PurchaseOrderItem, Shipment, Supplier
from .services import recalculate_po_total


class SupplierSerializer(serializers.ModelSerializer):
    po_count = serializers.IntegerField(source='purchase_orders.count', read_only=True)

    class Meta:
        model = Supplier
        fields = [
            'id', 'code', 'name', 'contact_person', 'email', 'phone', 'country',
            'category', 'lead_time_days', 'rating', 'status', 'payment_terms',
            'is_iso_certified', 'po_count', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class PurchaseOrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = PurchaseOrderItem
        fields = [
            'id', 'purchase_order', 'part_number', 'description',
            'quantity_ordered', 'quantity_received', 'unit_price', 'line_total',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'line_total', 'created_at', 'updated_at']

    def create(self, validated_data):
        item = super().create(validated_data)
        recalculate_po_total(item.purchase_order)
        return item

    def update(self, instance, validated_data):
        item = super().update(instance, validated_data)
        recalculate_po_total(item.purchase_order)
        return item


class PurchaseOrderSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    project_code = serializers.CharField(source='project.code', read_only=True)
    items = PurchaseOrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = PurchaseOrder
        fields = [
            'id', 'po_number', 'supplier', 'supplier_name', 'project', 'project_code',
            'created_by', 'status', 'order_date', 'expected_delivery_date',
            'actual_delivery_date', 'currency', 'total_amount', 'notes',
            'items', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_by', 'total_amount', 'created_at', 'updated_at']
        extra_kwargs = {'po_number': {'required': False}}

    def validate(self, attrs):
        order_date = attrs.get('order_date', getattr(self.instance, 'order_date', None))
        expected = attrs.get('expected_delivery_date', getattr(self.instance, 'expected_delivery_date', None))
        if order_date and expected and expected < order_date:
            raise serializers.ValidationError(
                {'expected_delivery_date': 'Expected delivery date cannot precede order date.'}
            )
        return attrs

    def create(self, validated_data):
        if not validated_data.get('po_number'):
            validated_data['po_number'] = generate_code('PO', PurchaseOrder, field_name='po_number')
        request = self.context.get('request')
        if request:
            validated_data['created_by'] = request.user
        return super().create(validated_data)


class ReceivePOItemSerializer(serializers.Serializer):
    item_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1)
    inventory_sku = serializers.CharField(required=False, allow_blank=True)


class InventoryItemSerializer(serializers.ModelSerializer):
    facility_code = serializers.CharField(source='facility.code', read_only=True)
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    quantity_available = serializers.IntegerField(read_only=True)
    stock_status = serializers.CharField(read_only=True)

    class Meta:
        model = InventoryItem
        fields = [
            'id', 'sku', 'name', 'description', 'category', 'facility', 'facility_code',
            'supplier', 'supplier_name', 'unit_of_measure', 'quantity_on_hand',
            'quantity_reserved', 'quantity_available', 'reorder_level', 'stock_status',
            'unit_cost', 'storage_bin', 'last_restocked_at', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'last_restocked_at', 'created_at', 'updated_at']


class InventoryAdjustSerializer(serializers.Serializer):
    delta = serializers.IntegerField()
    reason = serializers.CharField(required=False, allow_blank=True, default='')


class ShipmentSerializer(serializers.ModelSerializer):
    po_number = serializers.CharField(source='purchase_order.po_number', read_only=True)
    project_code = serializers.CharField(source='project.code', read_only=True)
    customer_org_name = serializers.CharField(source='customer_org.name', read_only=True)

    class Meta:
        model = Shipment
        fields = [
            'id', 'tracking_number', 'purchase_order', 'po_number', 'project',
            'project_code', 'customer_org', 'customer_org_name', 'direction',
            'carrier', 'origin', 'destination', 'status', 'shipped_date',
            'estimated_arrival', 'actual_arrival', 'weight_kg', 'notes',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
        extra_kwargs = {'tracking_number': {'required': False}}

    def create(self, validated_data):
        if not validated_data.get('tracking_number'):
            validated_data['tracking_number'] = generate_code(
                'SHP', Shipment, field_name='tracking_number'
            )
        return super().create(validated_data)
