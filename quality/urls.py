from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AuditViewSet,
    CAPAViewSet,
    CertificationViewSet,
    DefectRecordViewSet,
    NCRViewSet,
)

router = DefaultRouter()
router.register('ncrs', NCRViewSet, basename='ncr')
router.register('capas', CAPAViewSet, basename='capa')
router.register('audits', AuditViewSet, basename='audit')
router.register('certifications', CertificationViewSet, basename='certification')
router.register('defects', DefectRecordViewSet, basename='defect')

urlpatterns = [
    path('', include(router.urls)),
]
