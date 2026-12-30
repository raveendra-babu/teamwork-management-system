from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from common.permissions import CustomerScopedQuerysetMixin, make_role_permission

from .models import EOLNotice, RMARequest, RepairCase, SparePart, WarrantyClaim
from .serializers import (
    AddRepairPartSerializer,
    EOLNoticeSerializer,
    RMARequestSerializer,
    RMATransitionSerializer,
    RepairCaseSerializer,
    RepairPartUsageSerializer,
    SparePartSerializer,
    WarrantyClaimSerializer,
    WarrantyDecisionSerializer,
)
from .services import consume_spare_part_for_repair, transition_rma_status

SupportWritePermission = make_role_permission({'SUPPORT_ENGINEER', 'QUALITY_ENGINEER', 'PROGRAM_MANAGER'})


class SparePartViewSet(viewsets.ModelViewSet):
    queryset = SparePart.objects.select_related('inventory_item').prefetch_related('compatible_projects').all()
    serializer_class = SparePartSerializer
    permission_classes = [SupportWritePermission]
    filterset_fields = ['status', 'compatible_projects']
    search_fields = ['part_number', 'name', 'description']
    ordering_fields = ['part_number', 'stock_quantity', 'unit_price']


class RMARequestViewSet(CustomerScopedQuerysetMixin, viewsets.ModelViewSet):
    queryset = RMARequest.objects.select_related(
        'customer_org', 'project', 'requested_by', 'assigned_to'
    ).all()
    serializer_class = RMARequestSerializer
    filterset_fields = ['customer_org', 'project', 'issue_category', 'status', 'resolution_type']
    search_fields = ['rma_number', 'product_sku', 'serial_number', 'description']
    ordering_fields = ['created_at', 'requested_at', 'status']

    def get_permissions(self):
        # Customers are allowed to submit their own RMA requests
        if self.action in ['list', 'retrieve', 'create']:
            return [permissions.IsAuthenticated()]
        return [SupportWritePermission()]

    @action(detail=True, methods=['post'], url_path='transition-status')
    def transition_status(self, request, pk=None):
        rma = self.get_object()
        serializer = RMATransitionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            transition_rma_status(
                rma,
                serializer.validated_data['status'],
                serializer.validated_data.get('resolution_type'),
            )
        except DjangoValidationError as exc:
            return Response({'detail': exc.message}, status=status.HTTP_400_BAD_REQUEST)
        return Response(RMARequestSerializer(rma).data)


class RepairCaseViewSet(CustomerScopedQuerysetMixin, viewsets.ModelViewSet):
    queryset = RepairCase.objects.select_related('rma', 'technician').prefetch_related('part_usages__spare_part').all()
    serializer_class = RepairCaseSerializer
    permission_classes = [SupportWritePermission]
    customer_org_field = 'rma__customer_org'
    filterset_fields = ['rma', 'technician', 'status']
    search_fields = ['case_number', 'rma__rma_number', 'diagnosis', 'repair_notes']
    ordering_fields = ['created_at', 'status', 'repair_cost']

    @action(detail=True, methods=['post'], url_path='add-part')
    def add_part(self, request, pk=None):
        repair_case = self.get_object()
        serializer = AddRepairPartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            usage = consume_spare_part_for_repair(
                repair_case,
                serializer.validated_data['spare_part'],
                serializer.validated_data['quantity'],
            )
        except DjangoValidationError as exc:
            return Response({'detail': exc.message}, status=status.HTTP_400_BAD_REQUEST)
        return Response(
            {
                'usage': RepairPartUsageSerializer(usage).data,
                'repair_case': RepairCaseSerializer(repair_case).data,
            },
            status=status.HTTP_201_CREATED,
        )


class WarrantyClaimViewSet(CustomerScopedQuerysetMixin, viewsets.ModelViewSet):
    queryset = WarrantyClaim.objects.select_related('customer_org', 'project', 'rma', 'reviewed_by').all()
    serializer_class = WarrantyClaimSerializer
    filterset_fields = ['customer_org', 'project', 'status', 'product_sku']
    search_fields = ['claim_number', 'product_sku', 'serial_number', 'decision_notes']
    ordering_fields = ['created_at', 'warranty_expiry_date', 'claim_amount', 'status']

    def get_permissions(self):
        if self.action in ['list', 'retrieve', 'create']:
            return [permissions.IsAuthenticated()]
        return [SupportWritePermission()]

    @action(detail=True, methods=['post'])
    def review(self, request, pk=None):
        claim = self.get_object()
        serializer = WarrantyDecisionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        claim.status = serializer.validated_data['status']
        claim.decision_notes = serializer.validated_data.get('decision_notes', claim.decision_notes)
        claim.reviewed_by = request.user
        claim.reviewed_at = timezone.now()
        claim.save(update_fields=['status', 'decision_notes', 'reviewed_by', 'reviewed_at', 'updated_at'])
        return Response(WarrantyClaimSerializer(claim).data)


class EOLNoticeViewSet(viewsets.ModelViewSet):
    queryset = EOLNotice.objects.select_related('project', 'issued_by').all()
    serializer_class = EOLNoticeSerializer
    permission_classes = [SupportWritePermission]
    filterset_fields = ['status', 'project', 'product_sku']
    search_fields = ['notice_number', 'title', 'product_sku', 'replacement_sku', 'description']
    ordering_fields = ['last_time_buy_date', 'end_of_service_date', 'status']

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_customer:
            return qs.filter(status=EOLNotice.Status.PUBLISHED)
        return qs

    @action(detail=True, methods=['post'])
    def publish(self, request, pk=None):
        notice = self.get_object()
        notice.status = EOLNotice.Status.PUBLISHED
        notice.published_at = timezone.now()
        notice.save(update_fields=['status', 'published_at', 'updated_at'])
        return Response(EOLNoticeSerializer(notice).data)
