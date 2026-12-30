from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from common.models import TimeStampedModel


class NonConformanceReport(TimeStampedModel):
    class Source(models.TextChoices):
        INTERNAL = 'INTERNAL', 'Internal Manufacturing'
        SUPPLIER = 'SUPPLIER', 'Supplier Material'
        CUSTOMER = 'CUSTOMER', 'Customer Complaint'

    class Severity(models.TextChoices):
        MINOR = 'MINOR', 'Minor'
        MAJOR = 'MAJOR', 'Major'
        CRITICAL = 'CRITICAL', 'Critical'

    class Status(models.TextChoices):
        OPEN = 'OPEN', 'Open'
        UNDER_INVESTIGATION = 'UNDER_INVESTIGATION', 'Under Investigation'
        CONTAINMENT = 'CONTAINMENT', 'Containment'
        CAPA_REQUIRED = 'CAPA_REQUIRED', 'CAPA Required'
        CLOSED = 'CLOSED', 'Closed'
        REJECTED = 'REJECTED', 'Rejected'

    ncr_number = models.CharField(max_length=40, unique=True)
    title = models.CharField(max_length=200)
    description = models.TextField()
    project = models.ForeignKey(
        'projects.Project', on_delete=models.CASCADE, related_name='ncrs', null=True, blank=True
    )
    work_order = models.ForeignKey(
        'production.WorkOrder', on_delete=models.SET_NULL, related_name='ncrs', null=True, blank=True
    )
    inspection = models.ForeignKey(
        'production.QualityInspection', on_delete=models.SET_NULL, related_name='ncrs', null=True, blank=True
    )
    reported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='reported_ncrs'
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_ncrs'
    )
    source = models.CharField(max_length=16, choices=Source.choices, default=Source.INTERNAL, db_index=True)
    severity = models.CharField(max_length=16, choices=Severity.choices, default=Severity.MINOR, db_index=True)
    status = models.CharField(max_length=24, choices=Status.choices, default=Status.OPEN, db_index=True)
    affected_quantity = models.PositiveIntegerField(default=0)
    containment_action = models.TextField(blank=True)
    root_cause = models.TextField(blank=True)
    due_date = models.DateField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.ncr_number} – {self.title} [{self.severity}]'


class CAPARecord(TimeStampedModel):
    class CAPAType(models.TextChoices):
        CORRECTIVE = 'CORRECTIVE', 'Corrective Action'
        PREVENTIVE = 'PREVENTIVE', 'Preventive Action'

    class Status(models.TextChoices):
        OPEN = 'OPEN', 'Open'
        IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
        PENDING_VERIFICATION = 'PENDING_VERIFICATION', 'Pending Verification'
        VERIFIED = 'VERIFIED', 'Verified'
        CLOSED = 'CLOSED', 'Closed'
        OVERDUE = 'OVERDUE', 'Overdue'

    capa_number = models.CharField(max_length=40, unique=True)
    ncr = models.ForeignKey(
        NonConformanceReport, on_delete=models.SET_NULL, null=True, blank=True, related_name='capas'
    )
    project = models.ForeignKey(
        'projects.Project', on_delete=models.SET_NULL, null=True, blank=True, related_name='capas'
    )
    title = models.CharField(max_length=200)
    capa_type = models.CharField(max_length=16, choices=CAPAType.choices, default=CAPAType.CORRECTIVE, db_index=True)
    problem_statement = models.TextField()
    root_cause_analysis = models.TextField(blank=True)
    corrective_action = models.TextField(blank=True)
    preventive_action = models.TextField(blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='owned_capas'
    )
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='verified_capas'
    )
    status = models.CharField(max_length=24, choices=Status.choices, default=Status.OPEN, db_index=True)
    target_date = models.DateField()
    completed_date = models.DateField(null=True, blank=True)
    effectiveness_notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'CAPA record'

    def __str__(self):
        return f'{self.capa_number} – {self.title}'


class Audit(TimeStampedModel):
    class AuditType(models.TextChoices):
        INTERNAL = 'INTERNAL', 'Internal Audit'
        SUPPLIER = 'SUPPLIER', 'Supplier Audit'
        CUSTOMER = 'CUSTOMER', 'Customer Audit'
        ISO = 'ISO', 'ISO Compliance Audit'
        PROCESS = 'PROCESS', 'Process Audit'

    class Status(models.TextChoices):
        PLANNED = 'PLANNED', 'Planned'
        IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
        COMPLETED = 'COMPLETED', 'Completed'
        FOLLOW_UP = 'FOLLOW_UP', 'Follow-Up Required'
        CLOSED = 'CLOSED', 'Closed'

    audit_number = models.CharField(max_length=40, unique=True)
    title = models.CharField(max_length=200)
    audit_type = models.CharField(max_length=16, choices=AuditType.choices, default=AuditType.INTERNAL, db_index=True)
    facility = models.ForeignKey(
        'production.Facility', on_delete=models.SET_NULL, null=True, blank=True, related_name='audits'
    )
    project = models.ForeignKey(
        'projects.Project', on_delete=models.SET_NULL, null=True, blank=True, related_name='audits'
    )
    lead_auditor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='led_audits'
    )
    auditors = models.ManyToManyField(settings.AUTH_USER_MODEL, blank=True, related_name='audit_participations')
    scheduled_date = models.DateField()
    completed_date = models.DateField(null=True, blank=True)
    score = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PLANNED, db_index=True)
    findings_summary = models.TextField(blank=True)

    class Meta:
        ordering = ['-scheduled_date']

    def __str__(self):
        return f'{self.audit_number} – {self.title}'


class Certification(TimeStampedModel):
    class Status(models.TextChoices):
        ACTIVE = 'ACTIVE', 'Active'
        EXPIRING_SOON = 'EXPIRING_SOON', 'Expiring Soon'
        EXPIRED = 'EXPIRED', 'Expired'
        REVOKED = 'REVOKED', 'Revoked'

    cert_number = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=200)
    standard = models.CharField(max_length=100, db_index=True)
    issuing_body = models.CharField(max_length=200)
    facility = models.ForeignKey(
        'production.Facility', on_delete=models.CASCADE, related_name='certifications'
    )
    issue_date = models.DateField()
    expiry_date = models.DateField(db_index=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE, db_index=True)
    scope = models.TextField(blank=True)
    certificate_url = models.URLField(blank=True)

    class Meta:
        ordering = ['expiry_date']

    def __str__(self):
        return f'{self.standard} – {self.facility.code} ({self.cert_number})'


class DefectRecord(TimeStampedModel):
    class Category(models.TextChoices):
        COSMETIC = 'COSMETIC', 'Cosmetic'
        DIMENSIONAL = 'DIMENSIONAL', 'Dimensional'
        ELECTRICAL = 'ELECTRICAL', 'Electrical'
        FUNCTIONAL = 'FUNCTIONAL', 'Functional'
        PACKAGING = 'PACKAGING', 'Packaging'
        MATERIAL = 'MATERIAL', 'Material'

    class Severity(models.TextChoices):
        LOW = 'LOW', 'Low'
        MEDIUM = 'MEDIUM', 'Medium'
        HIGH = 'HIGH', 'High'
        CRITICAL = 'CRITICAL', 'Critical'

    defect_code = models.CharField(max_length=40, db_index=True)
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.FUNCTIONAL, db_index=True)
    description = models.TextField()
    work_order = models.ForeignKey(
        'production.WorkOrder', on_delete=models.SET_NULL, null=True, blank=True, related_name='defects'
    )
    ncr = models.ForeignKey(
        NonConformanceReport, on_delete=models.SET_NULL, null=True, blank=True, related_name='defects'
    )
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    severity = models.CharField(max_length=16, choices=Severity.choices, default=Severity.MEDIUM, db_index=True)
    detected_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='detected_defects'
    )
    detected_at = models.DateTimeField()

    class Meta:
        ordering = ['-detected_at']

    def __str__(self):
        return f'{self.defect_code} ({self.category}) x{self.quantity}'
