from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from common.models import TimeStampedModel


class Facility(TimeStampedModel):
    class Status(models.TextChoices):
        OPERATIONAL = 'OPERATIONAL', 'Operational'
        MAINTENANCE = 'MAINTENANCE', 'Under Maintenance'
        OFFLINE = 'OFFLINE', 'Offline'

    code = models.CharField(max_length=32, unique=True)
    name = models.CharField(max_length=200)
    location = models.CharField(max_length=200)
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    timezone = models.CharField(max_length=64, default='UTC')
    capacity_per_day = models.PositiveIntegerField(default=0)
    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='managed_facilities',
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPERATIONAL, db_index=True)

    class Meta:
        ordering = ['code']
        verbose_name_plural = 'Facilities'

    def __str__(self):
        return f'{self.code} – {self.name}'


class ProductionLine(TimeStampedModel):
    class LineType(models.TextChoices):
        SMT = 'SMT', 'SMT Electronics'
        ASSEMBLY = 'ASSEMBLY', 'Final Assembly'
        TESTING = 'TESTING', 'Testing & Calibration'
        PACKAGING = 'PACKAGING', 'Packaging'
        CNC = 'CNC', 'CNC Machining'

    class Status(models.TextChoices):
        ACTIVE = 'ACTIVE', 'Active'
        IDLE = 'IDLE', 'Idle'
        MAINTENANCE = 'MAINTENANCE', 'Maintenance'
        DOWN = 'DOWN', 'Down'

    facility = models.ForeignKey(Facility, on_delete=models.CASCADE, related_name='lines')
    code = models.CharField(max_length=32, unique=True)
    name = models.CharField(max_length=200)
    line_type = models.CharField(max_length=20, choices=LineType.choices, default=LineType.ASSEMBLY, db_index=True)
    capacity_per_hour = models.PositiveIntegerField(default=0)
    supervisor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='supervised_lines',
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE, db_index=True)

    class Meta:
        ordering = ['facility', 'code']

    def __str__(self):
        return f'{self.code} – {self.name} ({self.facility.code})'


class WorkOrder(TimeStampedModel):
    class Status(models.TextChoices):
        PLANNED = 'PLANNED', 'Planned'
        RELEASED = 'RELEASED', 'Released'
        IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
        ON_HOLD = 'ON_HOLD', 'On Hold'
        COMPLETED = 'COMPLETED', 'Completed'
        CANCELLED = 'CANCELLED', 'Cancelled'

    class Priority(models.TextChoices):
        LOW = 'LOW', 'Low'
        MEDIUM = 'MEDIUM', 'Medium'
        HIGH = 'HIGH', 'High'
        URGENT = 'URGENT', 'Urgent'

    order_number = models.CharField(max_length=40, unique=True)
    project = models.ForeignKey('projects.Project', on_delete=models.CASCADE, related_name='work_orders')
    facility = models.ForeignKey(Facility, on_delete=models.PROTECT, related_name='work_orders')
    production_line = models.ForeignKey(
        ProductionLine, on_delete=models.PROTECT, related_name='work_orders', null=True, blank=True
    )
    product_sku = models.CharField(max_length=64, db_index=True)
    product_name = models.CharField(max_length=200)
    planned_quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    actual_quantity = models.PositiveIntegerField(default=0)
    scrap_quantity = models.PositiveIntegerField(default=0)
    rework_quantity = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PLANNED, db_index=True)
    priority = models.CharField(max_length=16, choices=Priority.choices, default=Priority.MEDIUM, db_index=True)
    planned_start = models.DateTimeField()
    planned_end = models.DateTimeField()
    actual_start = models.DateTimeField(null=True, blank=True)
    actual_end = models.DateTimeField(null=True, blank=True)
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_work_orders',
    )
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def variance(self):
        return self.actual_quantity - self.planned_quantity

    @property
    def attainment_percent(self):
        if self.planned_quantity == 0:
            return 0.0
        return round((self.actual_quantity / self.planned_quantity) * 100, 2)

    @property
    def yield_rate(self):
        total = self.actual_quantity + self.scrap_quantity
        if total == 0:
            return 100.0
        return round((self.actual_quantity / total) * 100, 2)

    def __str__(self):
        return f'{self.order_number} – {self.product_sku}'


class ProductionOutputLog(TimeStampedModel):
    class Shift(models.TextChoices):
        MORNING = 'MORNING', 'Morning Shift'
        AFTERNOON = 'AFTERNOON', 'Afternoon Shift'
        NIGHT = 'NIGHT', 'Night Shift'

    work_order = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, related_name='output_logs')
    log_date = models.DateField()
    shift = models.CharField(max_length=16, choices=Shift.choices, default=Shift.MORNING)
    good_quantity = models.PositiveIntegerField(default=0)
    defect_quantity = models.PositiveIntegerField(default=0)
    downtime_minutes = models.PositiveIntegerField(default=0)
    operator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='production_logs',
    )
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-log_date', '-created_at']

    def __str__(self):
        return f'{self.work_order.order_number} ({self.log_date} {self.shift})'


class QualityInspection(TimeStampedModel):
    class InspectionType(models.TextChoices):
        IQC = 'IQC', 'Incoming Quality Control'
        IPQC = 'IPQC', 'In-Process Quality Control'
        FQC = 'FQC', 'Final Quality Control'
        OQC = 'OQC', 'Outgoing Quality Control'

    class Result(models.TextChoices):
        PASS = 'PASS', 'Pass'
        FAIL = 'FAIL', 'Fail'
        CONDITIONAL = 'CONDITIONAL', 'Conditional Pass'

    inspection_number = models.CharField(max_length=40, unique=True)
    work_order = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, related_name='inspections')
    production_line = models.ForeignKey(
        ProductionLine, on_delete=models.SET_NULL, null=True, blank=True, related_name='inspections'
    )
    inspection_type = models.CharField(max_length=10, choices=InspectionType.choices, default=InspectionType.IPQC)
    inspector = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='inspections_conducted',
    )
    inspected_at = models.DateTimeField()
    sample_size = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    passed_quantity = models.PositiveIntegerField(default=0)
    failed_quantity = models.PositiveIntegerField(default=0)
    result = models.CharField(max_length=16, choices=Result.choices, default=Result.PASS, db_index=True)
    remarks = models.TextField(blank=True)

    class Meta:
        ordering = ['-inspected_at']

    def __str__(self):
        return f'{self.inspection_number} – {self.result}'
