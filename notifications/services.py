from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.utils import timezone

from projects.models import Project, ProjectMilestone
from quality.models import CAPARecord, Certification, NonConformanceReport
from supply_chain.models import Shipment

from .models import Notification

User = get_user_model()


def _create_notification_once(recipient, notification_type, severity, title, message, related_model='', related_object_id=None, dedupe_key=''):
    if dedupe_key and Notification.objects.filter(
        recipient=recipient, dedupe_key=dedupe_key, is_read=False
    ).exists():
        return None
    return Notification.objects.create(
        recipient=recipient,
        notification_type=notification_type,
        severity=severity,
        title=title,
        message=message,
        related_model=related_model,
        related_object_id=related_object_id,
        dedupe_key=dedupe_key,
    )


def _users_with_roles(roles):
    return list(User.objects.filter(role__in=roles, is_active=True))


def generate_system_alerts(cert_expiry_days=None):
    """
    Scan FactoryIQ records for project delays, quality issues, delayed shipments,
    and expiring certifications, creating unread alerts without duplicating
    identical active notifications.
    """
    today = timezone.now().date()
    cert_days = cert_expiry_days if cert_expiry_days is not None else settings.CERT_EXPIRY_ALERT_DAYS
    cert_cutoff = today + timedelta(days=cert_days)
    created = {
        'project_delays': 0,
        'quality_issues': 0,
        'shipment_alerts': 0,
        'certification_expiry': 0,
    }

    # 1. Project delay alerts
    pm_recipients = _users_with_roles(['ADMIN', 'PROGRAM_MANAGER'])
    delayed_projects = Project.objects.filter(
        health_status__in=[Project.HealthStatus.DELAYED, Project.HealthStatus.CRITICAL]
    )
    for project in delayed_projects:
        recipients = list({*pm_recipients, *([project.project_manager] if project.project_manager else [])})
        severity = (
            Notification.Severity.CRITICAL
            if project.health_status == Project.HealthStatus.CRITICAL
            else Notification.Severity.HIGH
        )
        for user in recipients:
            n = _create_notification_once(
                recipient=user,
                notification_type=Notification.NotificationType.PROJECT_DELAY,
                severity=severity,
                title=f'Project {project.code} is {project.health_status}',
                message=f'Project "{project.name}" is marked {project.health_status} (target: {project.target_date}, progress: {project.progress_percent}%).',
                related_model='projects.Project',
                related_object_id=project.id,
                dedupe_key=f'proj_delay:{project.id}:{project.health_status}',
            )
            if n:
                created['project_delays'] += 1

    overdue_milestones = ProjectMilestone.objects.exclude(
        status=ProjectMilestone.Status.COMPLETED
    ).filter(due_date__lt=today).select_related('project', 'owner')
    for ms in overdue_milestones:
        recipients = list({*pm_recipients, *([ms.owner] if ms.owner else [])})
        for user in recipients:
            n = _create_notification_once(
                recipient=user,
                notification_type=Notification.NotificationType.PROJECT_DELAY,
                severity=Notification.Severity.WARNING,
                title=f'Overdue milestone: {ms.title}',
                message=f'Milestone "{ms.title}" on project {ms.project.code} was due on {ms.due_date}.',
                related_model='projects.ProjectMilestone',
                related_object_id=ms.id,
                dedupe_key=f'ms_overdue:{ms.id}',
            )
            if n:
                created['project_delays'] += 1

    # 2. Quality issue alerts (critical/major open NCRs & overdue CAPAs)
    qa_recipients = _users_with_roles(['ADMIN', 'QUALITY_ENGINEER', 'PRODUCTION_MANAGER'])
    open_ncrs = NonConformanceReport.objects.filter(
        severity__in=[NonConformanceReport.Severity.MAJOR, NonConformanceReport.Severity.CRITICAL]
    ).exclude(status__in=[NonConformanceReport.Status.CLOSED, NonConformanceReport.Status.REJECTED])
    for ncr in open_ncrs:
        severity = (
            Notification.Severity.CRITICAL
            if ncr.severity == NonConformanceReport.Severity.CRITICAL
            else Notification.Severity.HIGH
        )
        for user in qa_recipients:
            n = _create_notification_once(
                recipient=user,
                notification_type=Notification.NotificationType.QUALITY_ISSUE,
                severity=severity,
                title=f'{ncr.severity} NCR Open: {ncr.ncr_number}',
                message=f'{ncr.title} (status: {ncr.status}, affected qty: {ncr.affected_quantity}).',
                related_model='quality.NonConformanceReport',
                related_object_id=ncr.id,
                dedupe_key=f'ncr_open:{ncr.id}:{ncr.status}',
            )
            if n:
                created['quality_issues'] += 1

    overdue_capas = CAPARecord.objects.exclude(
        status__in=[CAPARecord.Status.VERIFIED, CAPARecord.Status.CLOSED]
    ).filter(target_date__lt=today)
    for capa in overdue_capas:
        recipients = list({*qa_recipients, *([capa.owner] if capa.owner else [])})
        for user in recipients:
            n = _create_notification_once(
                recipient=user,
                notification_type=Notification.NotificationType.QUALITY_ISSUE,
                severity=Notification.Severity.HIGH,
                title=f'Overdue CAPA: {capa.capa_number}',
                message=f'CAPA "{capa.title}" missed target date {capa.target_date}.',
                related_model='quality.CAPARecord',
                related_object_id=capa.id,
                dedupe_key=f'capa_overdue:{capa.id}',
            )
            if n:
                created['quality_issues'] += 1

    # 3. Shipment alerts
    sc_recipients = _users_with_roles(['ADMIN', 'SUPPLY_CHAIN_MANAGER'])
    delayed_shipments = Shipment.objects.filter(status=Shipment.Status.DELAYED)
    for shp in delayed_shipments:
        for user in sc_recipients:
            n = _create_notification_once(
                recipient=user,
                notification_type=Notification.NotificationType.SHIPMENT_ALERT,
                severity=Notification.Severity.WARNING,
                title=f'Shipment Delayed: {shp.tracking_number}',
                message=f'{shp.direction} shipment via {shp.carrier} from {shp.origin} to {shp.destination} is delayed.',
                related_model='supply_chain.Shipment',
                related_object_id=shp.id,
                dedupe_key=f'shp_delayed:{shp.id}',
            )
            if n:
                created['shipment_alerts'] += 1

    # 4. Certification expiry alerts
    expiring_certs = Certification.objects.exclude(status=Certification.Status.REVOKED).filter(
        expiry_date__lte=cert_cutoff
    ).select_related('facility')
    for cert in expiring_certs:
        is_expired = cert.expiry_date < today
        severity = Notification.Severity.CRITICAL if is_expired else Notification.Severity.WARNING
        label = 'EXPIRED' if is_expired else 'Expiring Soon'
        for user in qa_recipients:
            n = _create_notification_once(
                recipient=user,
                notification_type=Notification.NotificationType.CERT_EXPIRY,
                severity=severity,
                title=f'Certification {label}: {cert.standard} ({cert.facility.code})',
                message=f'Certificate {cert.cert_number} ({cert.name}) {"expired" if is_expired else "expires"} on {cert.expiry_date}.',
                related_model='quality.Certification',
                related_object_id=cert.id,
                dedupe_key=f'cert_exp:{cert.id}:{label}',
            )
            if n:
                created['certification_expiry'] += 1

    created['total'] = sum(created.values())
    return created
