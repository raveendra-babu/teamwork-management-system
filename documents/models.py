from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from common.models import TimeStampedModel


class Document(TimeStampedModel):
    class DocType(models.TextChoices):
        BOM = 'BOM', 'Bill of Materials'
        DRAWING = 'DRAWING', 'Engineering Drawing'
        SOP = 'SOP', 'Standard Operating Procedure'
        SPEC = 'SPEC', 'Specification'
        QUALITY_MANUAL = 'QUALITY_MANUAL', 'Quality Manual'
        REPORT = 'REPORT', 'Report'
        CERTIFICATE = 'CERTIFICATE', 'Certificate'
        OTHER = 'OTHER', 'Other'

    class Status(models.TextChoices):
        DRAFT = 'DRAFT', 'Draft'
        IN_REVIEW = 'IN_REVIEW', 'In Review'
        APPROVED = 'APPROVED', 'Approved'
        SUPERSEDED = 'SUPERSEDED', 'Superseded'
        OBSOLETE = 'OBSOLETE', 'Obsolete'

    doc_number = models.CharField(max_length=40, unique=True)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    doc_type = models.CharField(max_length=24, choices=DocType.choices, default=DocType.SPEC, db_index=True)
    project = models.ForeignKey(
        'projects.Project', on_delete=models.SET_NULL, null=True, blank=True, related_name='documents'
    )
    customer_org = models.ForeignKey(
        'accounts.Organization', on_delete=models.SET_NULL, null=True, blank=True, related_name='documents'
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='owned_documents'
    )
    current_version = models.CharField(max_length=32, default='1.0')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT, db_index=True)
    tags = models.JSONField(default=list, blank=True)
    is_customer_visible = models.BooleanField(default=False)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return f'{self.doc_number} – {self.title} (v{self.current_version})'


class DocumentRevision(TimeStampedModel):
    class ApprovalStatus(models.TextChoices):
        DRAFT = 'DRAFT', 'Draft'
        PENDING_APPROVAL = 'PENDING_APPROVAL', 'Pending Approval'
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'

    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='revisions')
    revision_number = models.CharField(max_length=32)
    file = models.FileField(upload_to='documents/%Y/%m/', null=True, blank=True)
    file_name = models.CharField(max_length=255, blank=True)
    file_size = models.PositiveBigIntegerField(default=0)
    mime_type = models.CharField(max_length=120, blank=True)
    checksum_sha256 = models.CharField(max_length=64, blank=True)
    change_summary = models.TextField(blank=True)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='uploaded_revisions'
    )
    approval_status = models.CharField(
        max_length=24, choices=ApprovalStatus.choices, default=ApprovalStatus.DRAFT, db_index=True
    )
    is_current = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']
        unique_together = ('document', 'revision_number')

    def __str__(self):
        return f'{self.document.doc_number} Rev {self.revision_number}'


class DocumentApproval(TimeStampedModel):
    class Decision(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'

    revision = models.ForeignKey(DocumentRevision, on_delete=models.CASCADE, related_name='approvals')
    approver = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='document_approvals'
    )
    decision = models.CharField(max_length=16, choices=Decision.choices, default=Decision.PENDING, db_index=True)
    comments = models.TextField(blank=True)
    decided_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ('revision', 'approver')

    def __str__(self):
        return f'{self.revision} – {self.approver.email}: {self.decision}'


class BOMRecord(TimeStampedModel):
    class Status(models.TextChoices):
        DRAFT = 'DRAFT', 'Draft'
        ACTIVE = 'ACTIVE', 'Active'
        OBSOLETE = 'OBSOLETE', 'Obsolete'

    bom_number = models.CharField(max_length=40, unique=True)
    project = models.ForeignKey('projects.Project', on_delete=models.CASCADE, related_name='boms')
    document = models.ForeignKey(
        Document, on_delete=models.SET_NULL, null=True, blank=True, related_name='bom_records'
    )
    product_sku = models.CharField(max_length=64, db_index=True)
    product_name = models.CharField(max_length=200)
    version = models.CharField(max_length=24, default='1.0')
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.DRAFT, db_index=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='created_boms'
    )
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'BOM record'

    @property
    def total_estimated_cost(self):
        return sum(
            (item.quantity_per_assembly * item.unit_cost for item in self.items.all()),
            Decimal('0.00'),
        )

    def __str__(self):
        return f'{self.bom_number} – {self.product_sku} (v{self.version})'


class BOMItem(TimeStampedModel):
    bom = models.ForeignKey(BOMRecord, on_delete=models.CASCADE, related_name='items')
    line_number = models.PositiveIntegerField(default=1)
    part_number = models.CharField(max_length=64, db_index=True)
    description = models.CharField(max_length=255)
    reference_designator = models.CharField(max_length=120, blank=True)
    quantity_per_assembly = models.DecimalField(
        max_digits=12, decimal_places=4, validators=[MinValueValidator(Decimal('0.0001'))]
    )
    unit_of_measure = models.CharField(max_length=24, default='PCS')
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    supplier = models.ForeignKey(
        'supply_chain.Supplier', on_delete=models.SET_NULL, null=True, blank=True, related_name='bom_items'
    )
    is_critical = models.BooleanField(default=False)

    class Meta:
        ordering = ['line_number', 'id']
        verbose_name = 'BOM item'

    def __str__(self):
        return f'{self.bom.bom_number} #{self.line_number}: {self.part_number}'


class EngineeringDrawing(TimeStampedModel):
    class CADFormat(models.TextChoices):
        STEP = 'STEP', 'STEP (.step/.stp)'
        DWG = 'DWG', 'AutoCAD DWG'
        DXF = 'DXF', 'DXF'
        PDF = 'PDF', 'PDF'
        IGES = 'IGES', 'IGES'
        OTHER = 'OTHER', 'Other'

    class Status(models.TextChoices):
        DRAFT = 'DRAFT', 'Draft'
        IN_REVIEW = 'IN_REVIEW', 'In Review'
        RELEASED = 'RELEASED', 'Released'
        OBSOLETE = 'OBSOLETE', 'Obsolete'

    drawing_number = models.CharField(max_length=40, unique=True)
    title = models.CharField(max_length=255)
    project = models.ForeignKey('projects.Project', on_delete=models.CASCADE, related_name='drawings')
    document = models.OneToOneField(
        Document, on_delete=models.SET_NULL, null=True, blank=True, related_name='engineering_drawing'
    )
    cad_format = models.CharField(max_length=16, choices=CADFormat.choices, default=CADFormat.PDF)
    scale = models.CharField(max_length=32, default='1:1')
    sheet_size = models.CharField(max_length=16, default='A3')
    drawn_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='drawn_drawings'
    )
    checked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='checked_drawings'
    )
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.DRAFT, db_index=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.drawing_number} – {self.title}'
