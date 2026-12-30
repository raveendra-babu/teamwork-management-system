from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    FacilityViewSet,
    ProductionLineViewSet,
    ProductionOutputLogViewSet,
    QualityInspectionViewSet,
    WorkOrderViewSet,
)

router = DefaultRouter()
router.register('facilities', FacilityViewSet, basename='facility')
router.register('lines', ProductionLineViewSet, basename='production-line')
router.register('work-orders', WorkOrderViewSet, basename='work-order')
router.register('output-logs', ProductionOutputLogViewSet, basename='output-log')
router.register('inspections', QualityInspectionViewSet, basename='quality-inspection')

urlpatterns = [
    path('', include(router.urls)),
]
