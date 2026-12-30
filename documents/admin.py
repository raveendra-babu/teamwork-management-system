from django.contrib import admin

from .models import (
    BOMItem,
    BOMRecord,
    Document,
    DocumentApproval,
    DocumentRevision,
    EngineeringDrawing,
)


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('doc_number', 'title', 'doc_type', 'current_version', 'status', 'is_customer_visible')
    list_filter = ('doc_type', 'status', 'is_customer_visible')


@admin.register(DocumentRevision)
class DocumentRevisionAdmin(admin.ModelAdmin):
    list_display = ('document', 'revision_number', 'file_name', 'approval_status', 'is_current')
    list_filter = ('approval_status', 'is_current')


@admin.register(DocumentApproval)
class DocumentApprovalAdmin(admin.ModelAdmin):
    list_display = ('revision', 'approver', 'decision', 'decided_at')
    list_filter = ('decision',)


@admin.register(BOMRecord)
class BOMRecordAdmin(admin.ModelAdmin):
    list_display = ('bom_number', 'product_sku', 'project', 'version', 'status')
    list_filter = ('status',)


@admin.register(BOMItem)
class BOMItemAdmin(admin.ModelAdmin):
    list_display = ('bom', 'line_number', 'part_number', 'quantity_per_assembly', 'unit_cost', 'is_critical')


@admin.register(EngineeringDrawing)
class EngineeringDrawingAdmin(admin.ModelAdmin):
    list_display = ('drawing_number', 'title', 'project', 'cad_format', 'status')
    list_filter = ('cad_format', 'status')
