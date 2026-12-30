from django.contrib import admin

from .models import Facility, ProductionLine, ProductionOutputLog, QualityInspection, WorkOrder


@admin.register(Facility)
class FacilityAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'city', 'country', 'status', 'capacity_per_day')
    list_filter = ('status', 'country')


@admin.register(ProductionLine)
class ProductionLineAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'facility', 'line_type', 'status', 'capacity_per_hour')
    list_filter = ('line_type', 'status', 'facility')


@admin.register(WorkOrder)
class WorkOrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'product_sku', 'project', 'facility', 'planned_quantity', 'actual_quantity', 'status')
    list_filter = ('status', 'priority', 'facility')
    search_fields = ('order_number', 'product_sku', 'product_name')


@admin.register(ProductionOutputLog)
class ProductionOutputLogAdmin(admin.ModelAdmin):
    list_display = ('work_order', 'log_date', 'shift', 'good_quantity', 'defect_quantity')
    list_filter = ('shift', 'log_date')


@admin.register(QualityInspection)
class QualityInspectionAdmin(admin.ModelAdmin):
    list_display = ('inspection_number', 'work_order', 'inspection_type', 'result', 'inspected_at')
    list_filter = ('inspection_type', 'result')
