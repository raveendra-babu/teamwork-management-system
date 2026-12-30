from django.urls import path

from .views import (
    AfterSalesStatsView,
    DashboardSummaryView,
    DeliveryPerformanceView,
    ProductionStatsView,
    ProjectStatsView,
    QualityStatsView,
)

urlpatterns = [
    path('dashboard/', DashboardSummaryView.as_view(), name='analytics-dashboard'),
    path('projects/', ProjectStatsView.as_view(), name='analytics-projects'),
    path('production/', ProductionStatsView.as_view(), name='analytics-production'),
    path('quality/', QualityStatsView.as_view(), name='analytics-quality'),
    path('delivery/', DeliveryPerformanceView.as_view(), name='analytics-delivery'),
    path('after-sales/', AfterSalesStatsView.as_view(), name='analytics-after-sales'),
]
