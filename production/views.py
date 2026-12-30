from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from common.permissions import CustomerScopedQuerysetMixin, make_role_permission

from .models import Facility, ProductionLine, ProductionOutputLog, QualityInspection, WorkOrder
from .serializers import (
    FacilitySerializer,
    LogOutputInputSerializer,
    ProductionLineSerializer,
    ProductionOutputLogSerializer,
    QualityInspectionSerializer,
    WorkOrderSerializer,
    WorkOrderStatusSerializer,
)
from .services import log_production_output, transition_work_order_status

ProductionWritePermission = make_role_permission({'PRODUCTION_MANAGER', 'PROGRAM_MANAGER'})
InspectionWritePermission = make_role_permission({'PRODUCTION_MANAGER', 'QUALITY_ENGINEER'})


class FacilityViewSet(viewsets.ModelViewSet):
    queryset = Facility.objects.select_related('manager').all()
    serializer_class = FacilitySerializer
    permission_classes = [ProductionWritePermission]
    filterset_fields = ['status', 'country', 'city']
    search_fields = ['code', 'name', 'location', 'city', 'country']
    ordering_fields = ['code', 'name', 'capacity_per_day']


class ProductionLineViewSet(viewsets.ModelViewSet):
    queryset = ProductionLine.objects.select_related('facility', 'supervisor').all()
    serializer_class = ProductionLineSerializer
    permission_classes = [ProductionWritePermission]
    filterset_fields = ['facility', 'line_type', 'status']
    search_fields = ['code', 'name', 'facility__code', 'facility__name']
    ordering_fields = ['code', 'capacity_per_hour', 'status']


class WorkOrderViewSet(CustomerScopedQuerysetMixin, viewsets.ModelViewSet):
    queryset = WorkOrder.objects.select_related('project', 'facility', 'production_line', 'assigned_to').all()
    serializer_class = WorkOrderSerializer
    permission_classes = [ProductionWritePermission]
    customer_org_field = 'project__customer_org'
    filterset_fields = ['project', 'facility', 'production_line', 'status', 'priority', 'product_sku']
    search_fields = ['order_number', 'product_sku', 'product_name', 'project__code']
    ordering_fields = ['order_number', 'planned_start', 'planned_end', 'planned_quantity', 'actual_quantity', 'status']

    @action(detail=True, methods=['post'], url_path='transition-status')
    def transition_status(self, request, pk=None):
        wo = self.get_object()
        serializer = WorkOrderStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            transition_work_order_status(wo, serializer.validated_data['status'])
        except DjangoValidationError as exc:
            return Response({'detail': exc.message}, status=status.HTTP_400_BAD_REQUEST)
        return Response(WorkOrderSerializer(wo).data)

    @action(detail=True, methods=['post'], url_path='log-output')
    def log_output(self, request, pk=None):
        wo = self.get_object()
        serializer = LogOutputInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        log = log_production_output(wo, serializer.validated_data, operator=request.user)
        return Response(
            {
                'log': ProductionOutputLogSerializer(log).data,
                'work_order': WorkOrderSerializer(wo).data,
            },
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=['get'], url_path='output-logs')
    def output_logs(self, request, pk=None):
        wo = self.get_object()
        qs = wo.output_logs.select_related('operator').all()
        page = self.paginate_queryset(qs)
        if page is not None:
            return self.get_paginated_response(ProductionOutputLogSerializer(page, many=True).data)
        return Response(ProductionOutputLogSerializer(qs, many=True).data)


class ProductionOutputLogViewSet(CustomerScopedQuerysetMixin, viewsets.ReadOnlyModelViewSet):
    queryset = ProductionOutputLog.objects.select_related('work_order', 'operator').all()
    serializer_class = ProductionOutputLogSerializer
    customer_org_field = 'work_order__project__customer_org'
    filterset_fields = ['work_order', 'shift', 'log_date', 'operator']
    search_fields = ['work_order__order_number', 'notes']
    ordering_fields = ['log_date', 'good_quantity', 'defect_quantity']


class QualityInspectionViewSet(CustomerScopedQuerysetMixin, viewsets.ModelViewSet):
    queryset = QualityInspection.objects.select_related('work_order', 'production_line', 'inspector').all()
    serializer_class = QualityInspectionSerializer
    permission_classes = [InspectionWritePermission]
    customer_org_field = 'work_order__project__customer_org'
    filterset_fields = ['work_order', 'production_line', 'inspection_type', 'result', 'inspector']
    search_fields = ['inspection_number', 'work_order__order_number', 'remarks']
    ordering_fields = ['inspected_at', 'result', 'sample_size']
