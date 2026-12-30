from django.core.exceptions import ValidationError as DjangoValidationError
from django.db.models import F
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from common.permissions import CustomerScopedQuerysetMixin, IsInternalUser, make_role_permission

from .models import InventoryItem, PurchaseOrder, PurchaseOrderItem, Shipment, Supplier
from .serializers import (
    InventoryAdjustSerializer,
    InventoryItemSerializer,
    PurchaseOrderItemSerializer,
    PurchaseOrderSerializer,
    ReceivePOItemSerializer,
    ShipmentSerializer,
    SupplierSerializer,
)
from .services import adjust_inventory_stock, recalculate_po_total, receive_po_item

SupplyChainWritePermission = make_role_permission({'SUPPLY_CHAIN_MANAGER', 'PRODUCTION_MANAGER'})


class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    permission_classes = [IsInternalUser, SupplyChainWritePermission]
    filterset_fields = ['category', 'status', 'country', 'is_iso_certified']
    search_fields = ['code', 'name', 'contact_person', 'email']
    ordering_fields = ['name', 'rating', 'lead_time_days', 'created_at']


class PurchaseOrderViewSet(viewsets.ModelViewSet):
    queryset = PurchaseOrder.objects.select_related('supplier', 'project', 'created_by').prefetch_related('items').all()
    serializer_class = PurchaseOrderSerializer
    permission_classes = [IsInternalUser, SupplyChainWritePermission]
    filterset_fields = ['supplier', 'project', 'status', 'currency']
    search_fields = ['po_number', 'supplier__name', 'project__code', 'notes']
    ordering_fields = ['order_date', 'expected_delivery_date', 'total_amount', 'status']

    @action(detail=True, methods=['post'], url_path='receive-item')
    def receive_item(self, request, pk=None):
        po = self.get_object()
        serializer = ReceivePOItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        po_item = po.items.filter(id=serializer.validated_data['item_id']).first()
        if not po_item:
            return Response({'detail': 'Purchase order item not found.'}, status=status.HTTP_404_NOT_FOUND)
        try:
            receive_po_item(
                po_item,
                serializer.validated_data['quantity'],
                serializer.validated_data.get('inventory_sku'),
            )
        except DjangoValidationError as exc:
            return Response({'detail': exc.message}, status=status.HTTP_400_BAD_REQUEST)
        return Response(PurchaseOrderSerializer(po).data)


class PurchaseOrderItemViewSet(viewsets.ModelViewSet):
    queryset = PurchaseOrderItem.objects.select_related('purchase_order').all()
    serializer_class = PurchaseOrderItemSerializer
    permission_classes = [IsInternalUser, SupplyChainWritePermission]
    filterset_fields = ['purchase_order', 'part_number']
    search_fields = ['part_number', 'description']

    def perform_destroy(self, instance):
        po = instance.purchase_order
        instance.delete()
        recalculate_po_total(po)


class InventoryItemViewSet(viewsets.ModelViewSet):
    queryset = InventoryItem.objects.select_related('facility', 'supplier').all()
    serializer_class = InventoryItemSerializer
    permission_classes = [IsInternalUser, SupplyChainWritePermission]
    filterset_fields = ['category', 'facility', 'supplier', 'unit_of_measure']
    search_fields = ['sku', 'name', 'description', 'storage_bin']
    ordering_fields = ['sku', 'quantity_on_hand', 'reorder_level', 'unit_cost']

    @action(detail=True, methods=['post'], url_path='adjust-stock')
    def adjust_stock(self, request, pk=None):
        item = self.get_object()
        serializer = InventoryAdjustSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            adjust_inventory_stock(item, serializer.validated_data['delta'])
        except DjangoValidationError as exc:
            return Response({'detail': exc.message}, status=status.HTTP_400_BAD_REQUEST)
        return Response(InventoryItemSerializer(item).data)

    @action(detail=False, methods=['get'], url_path='low-stock')
    def low_stock(self, request):
        qs = self.get_queryset().filter(quantity_on_hand__lte=F('reorder_level') + F('quantity_reserved'))
        page = self.paginate_queryset(qs)
        if page is not None:
            return self.get_paginated_response(InventoryItemSerializer(page, many=True).data)
        return Response(InventoryItemSerializer(qs, many=True).data)


class ShipmentViewSet(CustomerScopedQuerysetMixin, viewsets.ModelViewSet):
    queryset = Shipment.objects.select_related('purchase_order', 'project', 'customer_org').all()
    serializer_class = ShipmentSerializer
    permission_classes = [SupplyChainWritePermission]
    filterset_fields = ['direction', 'status', 'carrier', 'project', 'customer_org', 'purchase_order']
    search_fields = ['tracking_number', 'carrier', 'origin', 'destination', 'notes']
    ordering_fields = ['shipped_date', 'estimated_arrival', 'actual_arrival', 'status', 'created_at']
