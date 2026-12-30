from datetime import timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import CAPARecord, Certification, NonConformanceReport

ALLOWED_NCR_TRANSITIONS = {
    NonConformanceReport.Status.OPEN: {
        NonConformanceReport.Status.UNDER_INVESTIGATION,
        NonConformanceReport.Status.CONTAINMENT,
        NonConformanceReport.Status.REJECTED,
    },
    NonConformanceReport.Status.UNDER_INVESTIGATION: {
        NonConformanceReport.Status.CONTAINMENT,
        NonConformanceReport.Status.CAPA_REQUIRED,
        NonConformanceReport.Status.CLOSED,
        NonConformanceReport.Status.REJECTED,
    },
    NonConformanceReport.Status.CONTAINMENT: {
        NonConformanceReport.Status.CAPA_REQUIRED,
        NonConformanceReport.Status.CLOSED,
    },
    NonConformanceReport.Status.CAPA_REQUIRED: {
        NonConformanceReport.Status.CLOSED,
    },
    NonConformanceReport.Status.CLOSED: set(),
    NonConformanceReport.Status.REJECTED: set(),
}

ALLOWED_CAPA_TRANSITIONS = {
    CAPARecord.Status.OPEN: {CAPARecord.Status.IN_PROGRESS, CAPARecord.Status.OVERDUE},
    CAPARecord.Status.IN_PROGRESS: {CAPARecord.Status.PENDING_VERIFICATION, CAPARecord.Status.OVERDUE},
    CAPARecord.Status.PENDING_VERIFICATION: {CAPARecord.Status.VERIFIED, CAPARecord.Status.IN_PROGRESS},
    CAPARecord.Status.VERIFIED: {CAPARecord.Status.CLOSED},
    CAPARecord.Status.OVERDUE: {CAPARecord.Status.IN_PROGRESS, CAPARecord.Status.PENDING_VERIFICATION},
    CAPARecord.Status.CLOSED: set(),
}


@transaction.atomic
def transition_ncr_status(ncr, new_status):
    if new_status == ncr.status:
        return ncr
    allowed = ALLOWED_NCR_TRANSITIONS.get(ncr.status, set())
    if new_status not in allowed:
        raise ValidationError(f'Cannot transition NCR from {ncr.status} to {new_status}.')
    ncr.status = new_status
    if new_status == NonConformanceReport.Status.CLOSED:
        ncr.closed_at = timezone.now()
    ncr.save(update_fields=['status', 'closed_at', 'updated_at'])
    return ncr


@transaction.atomic
def transition_capa_status(capa, new_status, verifier=None):
    if new_status == capa.status:
        return capa
    allowed = ALLOWED_CAPA_TRANSITIONS.get(capa.status, set())
    if new_status not in allowed:
        raise ValidationError(f'Cannot transition CAPA from {capa.status} to {new_status}.')
    capa.status = new_status
    if new_status == CAPARecord.Status.VERIFIED and verifier:
        capa.verified_by = verifier
    if new_status in (CAPARecord.Status.VERIFIED, CAPARecord.Status.CLOSED) and not capa.completed_date:
        capa.completed_date = timezone.now().date()
    capa.save(update_fields=['status', 'verified_by', 'completed_date', 'updated_at'])
    return capa


def refresh_certification_statuses(days_threshold=None):
    """Update ACTIVE/EXPIRING_SOON/EXPIRED statuses based on current date."""
    days = days_threshold if days_threshold is not None else settings.CERT_EXPIRY_ALERT_DAYS
    today = timezone.now().date()
    warning_cutoff = today + timedelta(days=days)
    updated = 0
    for cert in Certification.objects.exclude(status=Certification.Status.REVOKED):
        if cert.expiry_date < today:
            new_status = Certification.Status.EXPIRED
        elif cert.expiry_date <= warning_cutoff:
            new_status = Certification.Status.EXPIRING_SOON
        else:
            new_status = Certification.Status.ACTIVE
        if cert.status != new_status:
            cert.status = new_status
            cert.save(update_fields=['status', 'updated_at'])
            updated += 1
    return updated
