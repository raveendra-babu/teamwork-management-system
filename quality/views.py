from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from common.permissions import CustomerScopedQuerysetMixin, make_role_permission

from .models import Audit, CAPARecord, Certification, DefectRecord, NonConformanceReport
from .serializers import (
    AuditSerializer,
    CAPARecordSerializer,
    CertificationSerializer,
    DefectRecordSerializer,
    NonConformanceReportSerializer,
    StatusTransitionSerializer,
)
from .services import refresh_certification_statuses, transition_capa_status, transition_ncr_status

QualityWritePermission = make_role_permission({'QUALITY_ENGINEER', 'PRODUCTION_MANAGER', 'PROGRAM_MANAGER'})


class NCRViewSet(CustomerScopedQuerysetMixin, viewsets.ModelViewSet):
    queryset = NonConformanceReport.objects.select_related(
        'project', 'work_order', 'inspection', 'reported_by', 'assigned_to'
    ).all()
    serializer_class = NonConformanceReportSerializer
    permission_classes = [QualityWritePermission]
    customer_org_field = 'project__customer_org'
    filterset_fields = ['project', 'work_order', 'source', 'severity', 'status', 'assigned_to']
    search_fields = ['ncr_number', 'title', 'description', 'root_cause']
    ordering_fields = ['created_at', 'due_date', 'severity', 'status']

    @action(detail=True, methods=['post'], url_path='transition-status')
    def transition_status(self, request, pk=None):
        ncr = self.get_object()
        serializer = StatusTransitionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            transition_ncr_status(ncr, serializer.validated_data['status'])
        except DjangoValidationError as exc:
            return Response({'detail': exc.message}, status=status.HTTP_400_BAD_REQUEST)
        return Response(NonConformanceReportSerializer(ncr).data)


class CAPAViewSet(CustomerScopedQuerysetMixin, viewsets.ModelViewSet):
    queryset = CAPARecord.objects.select_related('ncr', 'project', 'owner', 'verified_by').all()
    serializer_class = CAPARecordSerializer
    permission_classes = [QualityWritePermission]
    customer_org_field = 'project__customer_org'
    filterset_fields = ['ncr', 'project', 'capa_type', 'status', 'owner']
    search_fields = ['capa_number', 'title', 'problem_statement', 'corrective_action']
    ordering_fields = ['target_date', 'status', 'created_at']

    @action(detail=True, methods=['post'], url_path='transition-status')
    def transition_status(self, request, pk=None):
        capa = self.get_object()
        serializer = StatusTransitionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            transition_capa_status(capa, serializer.validated_data['status'], verifier=request.user)
        except DjangoValidationError as exc:
            return Response({'detail': exc.message}, status=status.HTTP_400_BAD_REQUEST)
        return Response(CAPARecordSerializer(capa).data)


class AuditViewSet(CustomerScopedQuerysetMixin, viewsets.ModelViewSet):
    queryset = Audit.objects.select_related('facility', 'project', 'lead_auditor').prefetch_related('auditors').all()
    serializer_class = AuditSerializer
    permission_classes = [QualityWritePermission]
    customer_org_field = 'project__customer_org'
    filterset_fields = ['audit_type', 'facility', 'project', 'status', 'lead_auditor']
    search_fields = ['audit_number', 'title', 'findings_summary']
    ordering_fields = ['scheduled_date', 'score', 'status']


class CertificationViewSet(viewsets.ModelViewSet):
    queryset = Certification.objects.select_related('facility').all()
    serializer_class = CertificationSerializer
    permission_classes = [QualityWritePermission]
    filterset_fields = ['standard', 'facility', 'status', 'issuing_body']
    search_fields = ['cert_number', 'name', 'standard', 'issuing_body']
    ordering_fields = ['expiry_date', 'issue_date', 'status']

    @action(detail=False, methods=['post'], url_path='refresh-statuses')
    def refresh_statuses(self, request):
        updated = refresh_certification_statuses()
        return Response({'updated_count': updated})


class DefectRecordViewSet(CustomerScopedQuerysetMixin, viewsets.ModelViewSet):
    queryset = DefectRecord.objects.select_related('work_order', 'ncr', 'detected_by').all()
    serializer_class = DefectRecordSerializer
    permission_classes = [QualityWritePermission]
    customer_org_field = 'work_order__project__customer_org'
    filterset_fields = ['category', 'severity', 'work_order', 'ncr']
    search_fields = ['defect_code', 'description']
    ordering_fields = ['detected_at', 'quantity', 'severity']
