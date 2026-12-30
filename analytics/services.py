from datetime import timedelta

from django.conf import settings
from django.db.models import Avg, Count, F, Q, Sum
from django.utils import timezone

from after_sales.models import EOLNotice, RMARequest, RepairCase, WarrantyClaim
from documents.models import Document
from production.models import Facility, QualityInspection, WorkOrder
from projects.models import Project, ProjectMilestone
from quality.models import Audit, CAPARecord, Certification, DefectRecord, NonConformanceReport
from supply_chain.models import InventoryItem, PurchaseOrder, Shipment


def _scope_qs(qs, user, field='customer_org'):
    if user.is_internal or user.is_superuser:
        return qs
    if not user.organization_id:
        return qs.none()
    return qs.filter(**{field: user.organization_id})


def _counts_by(qs, field):
    return {row[field]: row['count'] for row in qs.values(field).annotate(count=Count('id'))}


def get_project_statistics(user):
    projects = _scope_qs(Project.objects.all(), user, 'customer_org')
    milestones = _scope_qs(ProjectMilestone.objects.all(), user, 'project__customer_org')
    today = timezone.now().date()

    agg = projects.aggregate(
        total=Count('id'),
        avg_progress=Avg('progress_percent'),
        total_budget=Sum('budget'),
        total_spent=Sum('spent_budget'),
    )
    overdue_milestones = milestones.exclude(status=ProjectMilestone.Status.COMPLETED).filter(
        due_date__lt=today
    ).count()

    return {
        'total_projects': agg['total'] or 0,
        'average_progress_percent': round(float(agg['avg_progress'] or 0), 2),
        'total_budget': float(agg['total_budget'] or 0),
        'total_spent': float(agg['total_spent'] or 0),
        'by_stage': _counts_by(projects, 'stage'),
        'by_health_status': _counts_by(projects, 'health_status'),
        'by_priority': _counts_by(projects, 'priority'),
        'overdue_milestones': overdue_milestones,
        'total_milestones': milestones.count(),
    }


def get_production_statistics(user):
    work_orders = _scope_qs(WorkOrder.objects.all(), user, 'project__customer_org')
    inspections = _scope_qs(QualityInspection.objects.all(), user, 'work_order__project__customer_org')

    agg = work_orders.aggregate(
        total=Count('id'),
        planned_total=Sum('planned_quantity'),
        actual_total=Sum('actual_quantity'),
        scrap_total=Sum('scrap_quantity'),
        rework_total=Sum('rework_quantity'),
    )
    planned = agg['planned_total'] or 0
    actual = agg['actual_total'] or 0
    scrap = agg['scrap_total'] or 0
    total_produced = actual + scrap

    insp_total = inspections.count()
    insp_passed = inspections.filter(result=QualityInspection.Result.PASS).count()

    return {
        'total_work_orders': agg['total'] or 0,
        'by_status': _counts_by(work_orders, 'status'),
        'planned_quantity': planned,
        'actual_quantity': actual,
        'scrap_quantity': scrap,
        'rework_quantity': agg['rework_total'] or 0,
        'attainment_percent': round((actual / planned) * 100, 2) if planned > 0 else 0.0,
        'yield_rate_percent': round((actual / total_produced) * 100, 2) if total_produced > 0 else 100.0,
        'scrap_rate_percent': round((scrap / total_produced) * 100, 2) if total_produced > 0 else 0.0,
        'total_inspections': insp_total,
        'inspection_pass_rate_percent': round((insp_passed / insp_total) * 100, 2) if insp_total > 0 else 100.0,
        'facilities_operational': Facility.objects.filter(status=Facility.Status.OPERATIONAL).count(),
    }


def get_quality_statistics(user):
    ncrs = _scope_qs(NonConformanceReport.objects.all(), user, 'project__customer_org')
    capas = _scope_qs(CAPARecord.objects.all(), user, 'project__customer_org')
    today = timezone.now().date()
    expiring_cutoff = today + timedelta(days=settings.CERT_EXPIRY_ALERT_DAYS)

    overdue_capas = capas.exclude(
        status__in=[CAPARecord.Status.VERIFIED, CAPARecord.Status.CLOSED]
    ).filter(target_date__lt=today).count()

    result = {
        'total_ncrs': ncrs.count(),
        'open_ncrs': ncrs.exclude(status__in=[NonConformanceReport.Status.CLOSED, NonConformanceReport.Status.REJECTED]).count(),
        'ncrs_by_status': _counts_by(ncrs, 'status'),
        'ncrs_by_severity': _counts_by(ncrs, 'severity'),
        'ncrs_by_source': _counts_by(ncrs, 'source'),
        'total_capas': capas.count(),
        'overdue_capas': overdue_capas,
        'capas_by_status': _counts_by(capas, 'status'),
    }

    if user.is_internal or user.is_superuser:
        audits = Audit.objects.all()
        certs = Certification.objects.all()
        defects = DefectRecord.objects.all()
        result.update(
            {
                'total_audits': audits.count(),
                'average_audit_score': round(float(audits.aggregate(avg=Avg('score'))['avg'] or 0), 2),
                'defects_by_category': _counts_by(defects, 'category'),
                'total_defect_quantity': defects.aggregate(total=Sum('quantity'))['total'] or 0,
                'certifications_active': certs.filter(status=Certification.Status.ACTIVE).count(),
                'certifications_expiring_soon': certs.filter(
                    expiry_date__gte=today, expiry_date__lte=expiring_cutoff
                ).exclude(status=Certification.Status.REVOKED).count(),
                'certifications_expired': certs.filter(expiry_date__lt=today).exclude(
                    status=Certification.Status.REVOKED
                ).count(),
            }
        )
    return result


def get_delivery_performance(user):
    shipments = _scope_qs(Shipment.objects.all(), user, 'customer_org')
    delivered = shipments.filter(
        status=Shipment.Status.DELIVERED,
        actual_arrival__isnull=False,
        estimated_arrival__isnull=False,
    )
    delivered_count = delivered.count()
    on_time_count = delivered.filter(actual_arrival__lte=F('estimated_arrival')).count()

    data = {
        'total_shipments': shipments.count(),
        'shipments_by_status': _counts_by(shipments, 'status'),
        'shipments_by_direction': _counts_by(shipments, 'direction'),
        'delayed_shipments': shipments.filter(status=Shipment.Status.DELAYED).count(),
        'on_time_delivery_rate_percent': round((on_time_count / delivered_count) * 100, 2) if delivered_count > 0 else 100.0,
    }

    if user.is_internal or user.is_superuser:
        pos = PurchaseOrder.objects.all()
        inventory = InventoryItem.objects.all()
        low_stock = inventory.filter(quantity_on_hand__lte=F('reorder_level') + F('quantity_reserved')).count()
        out_of_stock = inventory.filter(quantity_on_hand__lte=F('quantity_reserved')).count()
        data.update(
            {
                'total_purchase_orders': pos.count(),
                'po_by_status': _counts_by(pos, 'status'),
                'po_total_value': float(pos.aggregate(total=Sum('total_amount'))['total'] or 0),
                'inventory_sku_count': inventory.count(),
                'low_stock_skus': low_stock,
                'out_of_stock_skus': out_of_stock,
            }
        )
    return data


def get_after_sales_statistics(user):
    rmas = _scope_qs(RMARequest.objects.all(), user, 'customer_org')
    claims = _scope_qs(WarrantyClaim.objects.all(), user, 'customer_org')
    repairs = _scope_qs(RepairCase.objects.all(), user, 'rma__customer_org')
    eol_qs = EOLNotice.objects.all()
    if user.is_customer:
        eol_qs = eol_qs.filter(status=EOLNotice.Status.PUBLISHED)

    return {
        'total_rmas': rmas.count(),
        'rmas_by_status': _counts_by(rmas, 'status'),
        'rmas_by_category': _counts_by(rmas, 'issue_category'),
        'open_repairs': repairs.exclude(status__in=[RepairCase.Status.COMPLETED, RepairCase.Status.UNREPAIRABLE]).count(),
        'total_warranty_claims': claims.count(),
        'warranty_claim_total_amount': float(claims.aggregate(total=Sum('claim_amount'))['total'] or 0),
        'claims_by_status': _counts_by(claims, 'status'),
        'published_eol_notices': eol_qs.filter(status=EOLNotice.Status.PUBLISHED).count(),
    }


def get_dashboard_summary(user):
    docs = _scope_qs(Document.objects.all(), user, 'customer_org')
    if user.is_customer:
        docs = docs.filter(is_customer_visible=True)

    return {
        'generated_at': timezone.now().isoformat(),
        'scope': 'ALL' if (user.is_internal or user.is_superuser) else f'ORG:{user.organization_id}',
        'projects': get_project_statistics(user),
        'production': get_production_statistics(user),
        'quality': get_quality_statistics(user),
        'delivery': get_delivery_performance(user),
        'after_sales': get_after_sales_statistics(user),
        'documents': {
            'total_documents': docs.count(),
            'by_status': _counts_by(docs, 'status'),
        },
    }
