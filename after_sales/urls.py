from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    EOLNoticeViewSet,
    RMARequestViewSet,
    RepairCaseViewSet,
    SparePartViewSet,
    WarrantyClaimViewSet,
)

router = DefaultRouter()
router.register('spare-parts', SparePartViewSet, basename='spare-part')
router.register('rmas', RMARequestViewSet, basename='rma')
router.register('repairs', RepairCaseViewSet, basename='repair-case')
router.register('warranty-claims', WarrantyClaimViewSet, basename='warranty-claim')
router.register('eol-notices', EOLNoticeViewSet, basename='eol-notice')

urlpatterns = [
    path('', include(router.urls)),
]
