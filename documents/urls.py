from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    BOMItemViewSet,
    BOMRecordViewSet,
    DocumentApprovalViewSet,
    DocumentRevisionViewSet,
    DocumentViewSet,
    EngineeringDrawingViewSet,
)

router = DefaultRouter()
router.register('revisions', DocumentRevisionViewSet, basename='document-revision')
router.register('approvals', DocumentApprovalViewSet, basename='document-approval')
router.register('boms', BOMRecordViewSet, basename='bom')
router.register('bom-items', BOMItemViewSet, basename='bom-item')
router.register('drawings', EngineeringDrawingViewSet, basename='engineering-drawing')
router.register('', DocumentViewSet, basename='document')

urlpatterns = [
    path('', include(router.urls)),
]
