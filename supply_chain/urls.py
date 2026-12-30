from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    InventoryItemViewSet,
    PurchaseOrderItemViewSet,
    PurchaseOrderViewSet,
    ShipmentViewSet,
    SupplierViewSet,
)

router = DefaultRouter()
router.register('suppliers', SupplierViewSet, basename='supplier')
router.register('purchase-orders', PurchaseOrderViewSet, basename='purchase-order')
router.register('po-items', PurchaseOrderItemViewSet, basename='po-item')
router.register('inventory', InventoryItemViewSet, basename='inventory')
router.register('shipments', ShipmentViewSet, basename='shipment')

urlpatterns = [
    path('', include(router.urls)),
]
