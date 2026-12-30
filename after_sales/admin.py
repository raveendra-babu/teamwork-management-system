from django.contrib import admin

from .models import EOLNotice, RMARequest, RepairCase, RepairPartUsage, SparePart, WarrantyClaim


@admin.register(SparePart)
class SparePartAdmin(admin.ModelAdmin):
    list_display = ('part_number', 'name', 'stock_quantity', 'unit_price', 'status')
    list_filter = ('status',)


@admin.register(RMARequest)
class RMAAdmin(admin.ModelAdmin):
    list_display = ('rma_number', 'customer_org', 'product_sku', 'issue_category', 'status', 'requested_at')
    list_filter = ('issue_category', 'status')


@admin.register(RepairCase)
class RepairCaseAdmin(admin.ModelAdmin):
    list_display = ('case_number', 'rma', 'technician', 'status', 'repair_cost')
    list_filter = ('status',)


@admin.register(RepairPartUsage)
class RepairPartUsageAdmin(admin.ModelAdmin):
    list_display = ('repair_case', 'spare_part', 'quantity', 'unit_cost_snapshot')


@admin.register(WarrantyClaim)
class WarrantyClaimAdmin(admin.ModelAdmin):
    list_display = ('claim_number', 'customer_org', 'product_sku', 'claim_amount', 'status')
    list_filter = ('status',)


@admin.register(EOLNotice)
class EOLNoticeAdmin(admin.ModelAdmin):
    list_display = ('notice_number', 'title', 'product_sku', 'last_time_buy_date', 'status')
    list_filter = ('status',)
