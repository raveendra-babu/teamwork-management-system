from django.conf import settings
from django.db import models

from common.models import TimeStampedModel


class Notification(TimeStampedModel):
    class NotificationType(models.TextChoices):
        PROJECT_DELAY = 'PROJECT_DELAY', 'Project Delay Alert'
        QUALITY_ISSUE = 'QUALITY_ISSUE', 'Quality Issue Alert'
        SHIPMENT_ALERT = 'SHIPMENT_ALERT', 'Shipment Alert'
        CERT_EXPIRY = 'CERT_EXPIRY', 'Certification Expiry Alert'
        APPROVAL_REQUIRED = 'APPROVAL_REQUIRED', 'Approval Required'
        SYSTEM = 'SYSTEM', 'System Notice'

    class Severity(models.TextChoices):
        INFO = 'INFO', 'Info'
        WARNING = 'WARNING', 'Warning'
        HIGH = 'HIGH', 'High'
        CRITICAL = 'CRITICAL', 'Critical'

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications'
    )
    notification_type = models.CharField(
        max_length=24, choices=NotificationType.choices, default=NotificationType.SYSTEM, db_index=True
    )
    severity = models.CharField(max_length=16, choices=Severity.choices, default=Severity.INFO, db_index=True)
    title = models.CharField(max_length=200)
    message = models.TextField()
    related_model = models.CharField(max_length=100, blank=True)
    related_object_id = models.PositiveIntegerField(null=True, blank=True)
    dedupe_key = models.CharField(max_length=150, blank=True, db_index=True)
    is_read = models.BooleanField(default=False, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'[{self.notification_type}] {self.title} -> {self.recipient.email}'


class AlertRule(TimeStampedModel):
    name = models.CharField(max_length=150, unique=True)
    notification_type = models.CharField(max_length=24, choices=Notification.NotificationType.choices)
    threshold_days = models.PositiveIntegerField(default=30)
    target_roles = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.notification_type})'
