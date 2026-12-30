from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import parsers, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from common.permissions import CustomerScopedQuerysetMixin, IsInternalUser, make_role_permission

from .models import (
    BOMItem,
    BOMRecord,
    Document,
    DocumentApproval,
    DocumentRevision,
    EngineeringDrawing,
)
from .serializers import (
    ApprovalDecisionSerializer,
    BOMItemSerializer,
    BOMRecordSerializer,
    DocumentApprovalSerializer,
    DocumentRevisionSerializer,
    DocumentSerializer,
    EngineeringDrawingSerializer,
    SubmitApprovalSerializer,
)
from .services import decide_revision_approval, submit_revision_for_approval

DocWritePermission = make_role_permission({'DOCUMENT_CONTROLLER', 'PROGRAM_MANAGER', 'QUALITY_ENGINEER'})


class DocumentViewSet(CustomerScopedQuerysetMixin, viewsets.ModelViewSet):
    queryset = Document.objects.select_related('project', 'customer_org', 'owner').all()
    serializer_class = DocumentSerializer
    permission_classes = [DocWritePermission]
    filterset_fields = ['doc_type', 'project', 'customer_org', 'status', 'is_customer_visible']
    search_fields = ['doc_number', 'title', 'description', 'current_version']
    ordering_fields = ['doc_number', 'title', 'updated_at', 'status']

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_customer:
            return qs.filter(is_customer_visible=True)
        return qs

    @action(detail=True, methods=['get'])
    def revisions(self, request, pk=None):
        doc = self.get_object()
        qs = doc.revisions.select_related('uploaded_by').prefetch_related('approvals__approver').all()
        return Response(DocumentRevisionSerializer(qs, many=True).data)


class DocumentRevisionViewSet(CustomerScopedQuerysetMixin, viewsets.ModelViewSet):
    queryset = DocumentRevision.objects.select_related('document', 'uploaded_by').prefetch_related('approvals__approver').all()
    serializer_class = DocumentRevisionSerializer
    permission_classes = [DocWritePermission]
    parser_classes = [parsers.MultiPartParser, parsers.FormParser, parsers.JSONParser]
    customer_org_field = 'document__customer_org'
    filterset_fields = ['document', 'approval_status', 'is_current']
    search_fields = ['revision_number', 'file_name', 'change_summary', 'document__doc_number']
    ordering_fields = ['created_at', 'revision_number']

    @action(detail=True, methods=['post'], url_path='submit-for-approval')
    def submit_for_approval(self, request, pk=None):
        revision = self.get_object()
        serializer = SubmitApprovalSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        approvals = submit_revision_for_approval(revision, serializer.validated_data['approver_ids'])
        return Response(DocumentApprovalSerializer(approvals, many=True).data, status=status.HTTP_201_CREATED)


class DocumentApprovalViewSet(viewsets.ModelViewSet):
    queryset = DocumentApproval.objects.select_related('revision__document', 'approver').all()
    serializer_class = DocumentApprovalSerializer
    permission_classes = [IsInternalUser]
    filterset_fields = ['revision', 'approver', 'decision']
    ordering_fields = ['created_at', 'decided_at']

    @action(detail=True, methods=['post'])
    def decide(self, request, pk=None):
        approval = self.get_object()
        if approval.approver_id != request.user.id and not (request.user.is_superuser or request.user.role == 'ADMIN'):
            return Response(
                {'detail': 'Only the assigned approver or an admin can record this decision.'},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = ApprovalDecisionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            decide_revision_approval(
                approval,
                serializer.validated_data['decision'],
                serializer.validated_data.get('comments', ''),
            )
        except DjangoValidationError as exc:
            return Response({'detail': exc.message}, status=status.HTTP_400_BAD_REQUEST)
        return Response(DocumentApprovalSerializer(approval).data)


class BOMRecordViewSet(CustomerScopedQuerysetMixin, viewsets.ModelViewSet):
    queryset = BOMRecord.objects.select_related('project', 'document', 'created_by').prefetch_related('items__supplier').all()
    serializer_class = BOMRecordSerializer
    permission_classes = [DocWritePermission]
    customer_org_field = 'project__customer_org'
    filterset_fields = ['project', 'status', 'product_sku']
    search_fields = ['bom_number', 'product_sku', 'product_name', 'notes']
    ordering_fields = ['bom_number', 'created_at', 'status']


class BOMItemViewSet(CustomerScopedQuerysetMixin, viewsets.ModelViewSet):
    queryset = BOMItem.objects.select_related('bom', 'supplier').all()
    serializer_class = BOMItemSerializer
    permission_classes = [DocWritePermission]
    customer_org_field = 'bom__project__customer_org'
    filterset_fields = ['bom', 'part_number', 'supplier', 'is_critical']
    search_fields = ['part_number', 'description', 'reference_designator']


class EngineeringDrawingViewSet(CustomerScopedQuerysetMixin, viewsets.ModelViewSet):
    queryset = EngineeringDrawing.objects.select_related('project', 'document', 'drawn_by', 'checked_by').all()
    serializer_class = EngineeringDrawingSerializer
    permission_classes = [DocWritePermission]
    customer_org_field = 'project__customer_org'
    filterset_fields = ['project', 'cad_format', 'status', 'sheet_size']
    search_fields = ['drawing_number', 'title', 'project__code']
    ordering_fields = ['drawing_number', 'status', 'created_at']
