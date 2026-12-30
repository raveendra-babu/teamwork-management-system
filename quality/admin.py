from django.contrib import admin

from .models import Audit, CAPARecord, Certification, DefectRecord, NonConformanceReport


@admin.register(NonConformanceReport)
class NCRAdmin(admin.ModelAdmin):
    list_display = ('ncr_number', 'title', 'source', 'severity', 'status', 'due_date')
    list_filter = ('source', 'severity', 'status')
    search_fields = ('ncr_number', 'title')


@admin.register(CAPARecord)
class CAPAAdmin(admin.ModelAdmin):
    list_display = ('capa_number', 'title', 'capa_type', 'status', 'target_date', 'owner')
    list_filter = ('capa_type', 'status')


@admin.register(Audit)
class AuditAdmin(admin.ModelAdmin):
    list_display = ('audit_number', 'title', 'audit_type', 'facility', 'status', 'score', 'scheduled_date')
    list_filter = ('audit_type', 'status')


@admin.register(Certification)
class CertificationAdmin(admin.ModelAdmin):
    list_display = ('cert_number', 'standard', 'facility', 'expiry_date', 'status')
    list_filter = ('status', 'standard')


@admin.register(DefectRecord)
class DefectRecordAdmin(admin.ModelAdmin):
    list_display = ('defect_code', 'category', 'severity', 'quantity', 'detected_at')
    list_filter = ('category', 'severity')
