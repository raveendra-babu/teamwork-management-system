from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .services import (
    get_after_sales_statistics,
    get_dashboard_summary,
    get_delivery_performance,
    get_production_statistics,
    get_project_statistics,
    get_quality_statistics,
)


class DashboardSummaryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(get_dashboard_summary(request.user))


class ProjectStatsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(get_project_statistics(request.user))


class ProductionStatsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(get_production_statistics(request.user))


class QualityStatsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(get_quality_statistics(request.user))


class DeliveryPerformanceView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(get_delivery_performance(request.user))


class AfterSalesStatsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(get_after_sales_statistics(request.user))
