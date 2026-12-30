from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from common.models import TimeStampedModel


class SparePart(TimeStampedModel):
    class Status(models.TextChoices):
        AVAILABLE = 'AVAILABLE', 'Available'
        LOW_STOCK = 'LOW_STOCK', 'Low Stock'
        BACKORDER = 'BACKORDER', 'Backorder'
        DISCONTINUED = 'DISCONTINUED', 'Discontinued'

    part_number = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    compatible_projects = models.ManyToManyField(
        'projects.Project', blank=True, related_name='spare_parts'
    )
    inventory_item = models.OneToOneField(
        'supply_chain.InventoryItem',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='spare_part',
    )
    unit_price = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    stock_quantity = models.PositiveIntegerField(default=0)
    reorder_level = models.PositiveIntegerField(default=5)
    lead_time_days = models.PositiveIntegerField(default=10)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.AVAILABLE, db_index=True)

    class Meta:
        ordering = ['part_number']

    def __str__(self):
        return f'{self.part_number} – {self.name}'


class RMARequest(TimeStampedModel):
    class IssueCategory(models.TextChoices):
        DEFECT = 'DEFECT', 'Product Defect'
        DAMAGE_IN_TRANSIT = 'DAMAGE_IN_TRANSIT', 'Damage in Transit'
        WRONG_ITEM = 'WRONG_ITEM', 'Wrong Item Shipped'
        PERFORMANCE = 'PERFORMANCE', 'Performance Issue'
        WARRANTY = 'WARRANTY', 'Warranty Replacement'

    class Status(models.TextChoices):
        REQUESTED = 'REQUESTED', 'Requested'
        APPROVED = 'APPROVED', 'Approved'
        IN_TRANSIT = 'IN_TRANSIT', 'Return In Transit'
        RECEIVED = 'RECEIVED', 'Received'
        DIAGNOSING = 'DIAGNOSING', 'Diagnosing'
        REPAIRING = 'REPAIRING', 'Repairing'
        REPLACED = 'REPLACED', 'Replaced'
        CLOSED = 'CLOSED', 'Closed'
        REJECTED = 'REJECTED', 'Rejected'

    class ResolutionType(models.TextChoices):
        REPAIR = 'REPAIR', 'Repair'
        REPLACE = 'REPLACE', 'Replace'
        REFUND = 'REFUND', 'Refund'
        CREDIT = 'CREDIT', 'Credit Note'
        NO_FAULT_FOUND = 'NO_FAULT_FOUND', 'No Fault Found'

    rma_number = models.CharField(max_length=40, unique=True)
    customer_org = models.ForeignKey(
        'accounts.Organization', on_delete=models.CASCADE, related_name='rma_requests'
    )
    project = models.ForeignKey(
        'projects.Project', on_delete=models.SET_NULL, null=True, blank=True, related_name='rma_requests'
    )
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='submitted_rmas'
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_rmas'
    )
    product_sku = models.CharField(max_length=64, db_index=True)
    serial_number = models.CharField(max_length=100, blank=True, db_index=True)
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    issue_category = models.CharField(max_length=24, choices=IssueCategory.choices, default=IssueCategory.DEFECT)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.REQUESTED, db_index=True)
    resolution_type = models.CharField(max_length=20, choices=ResolutionType.choices, blank=True)
    requested_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'RMA request'

    def __str__(self):
        return f'{self.rma_number} – {self.product_sku} [{self.status}]'


class RepairCase(TimeStampedModel):
    class Status(models.TextChoices):
        OPEN = 'OPEN', 'Open'
        IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
        WAITING_PARTS = 'WAITING_PARTS', 'Waiting for Parts'
        TESTING = 'TESTING', 'Testing'
        COMPLETED = 'COMPLETED', 'Completed'
        UNREPAIRABLE = 'UNREPAIRABLE', 'Unrepairable'

    case_number = models.CharField(max_length=40, unique=True)
    rma = models.ForeignKey(RMARequest, on_delete=models.CASCADE, related_name='repair_cases')
    technician = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='repair_cases'
    )
    spare_parts_used = models.ManyToManyField(
        SparePart, through='RepairPartUsage', related_name='repair_cases', blank=True
    )
    diagnosis = models.TextField(blank=True)
    repair_notes = models.TextField(blank=True)
    labor_hours = models.DecimalField(max_digits=7, decimal_places=2, default=Decimal('0.00'))
    repair_cost = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN, db_index=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.case_number} ({self.rma.rma_number})'


class RepairPartUsage(TimeStampedModel):
    repair_case = models.ForeignKey(RepairCase, on_delete=models.CASCADE, related_name='part_usages')
    spare_part = models.ForeignKey(SparePart, on_delete=models.PROTECT, related_name='usages')
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    unit_cost_snapshot = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))

    def __str__(self):
        return f'{self.repair_case.case_number}: {self.spare_part.part_number} x{self.quantity}'


class WarrantyClaim(TimeStampedModel):
    class Status(models.TextChoices):
        SUBMITTED = 'SUBMITTED', 'Submitted'
        UNDER_REVIEW = 'UNDER_REVIEW', 'Under Review'
        APPROVED = 'APPROVED', 'Approved'
        PARTIALLY_APPROVED = 'PARTIALLY_APPROVED', 'Partially Approved'
        REJECTED = 'REJECTED', 'Rejected'
        PAID = 'PAID', 'Paid'

    claim_number = models.CharField(max_length=40, unique=True)
    customer_org = models.ForeignKey(
        'accounts.Organization', on_delete=models.CASCADE, related_name='warranty_claims'
    )
    project = models.ForeignKey(
        'projects.Project', on_delete=models.SET_NULL, null=True, blank=True, related_name='warranty_claims'
    )
    rma = models.OneToOneField(
        RMARequest, on_delete=models.SET_NULL, null=True, blank=True, related_name='warranty_claim'
    )
    product_sku = models.CharField(max_length=64, db_index=True)
    serial_number = models.CharField(max_length=100, blank=True)
    purchase_date = models.DateField()
    warranty_expiry_date = models.DateField()
    claim_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    status = models.CharField(max_length=24, choices=Status.choices, default=Status.SUBMITTED, db_index=True)
    decision_notes = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_claims'
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def is_within_warranty(self):
        from django.utils import timezone
        return timezone.now().date() <= self.warranty_expiry_date

    def __str__(self):
        return f'{self.claim_number} – {self.product_sku} [{self.status}]'


class EOLNotice(TimeStampedModel):
    class Status(models.TextChoices):
        DRAFT = 'DRAFT', 'Draft'
        PUBLISHED = 'PUBLISHED', 'Published'
        ARCHIVED = 'ARCHIVED', 'Archived'

    notice_number = models.CharField(max_length=40, unique=True)
    title = models.CharField(max_length=200)
    project = models.ForeignKey(
        'projects.Project', on_delete=models.SET_NULL, null=True, blank=True, related_name='eol_notices'
    )
    product_sku = models.CharField(max_length=64, db_index=True)
    description = models.TextField()
    last_time_buy_date = models.DateField()
    end_of_service_date = models.DateField()
    replacement_sku = models.CharField(max_length=64, blank=True)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.DRAFT, db_index=True)
    issued_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='issued_eol_notices'
    )
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'EOL notice'

    def __str__(self):
        return f'{self.notice_number} – {self.product_sku}'
