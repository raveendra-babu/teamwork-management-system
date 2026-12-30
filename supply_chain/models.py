from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from common.models import TimeStampedModel


class Supplier(TimeStampedModel):
    class Category(models.TextChoices):
        RAW_MATERIAL = 'RAW_MATERIAL', 'Raw Material'
        ELECTRONICS = 'ELECTRONICS', 'Electronics'
        MECHANICAL = 'MECHANICAL', 'Mechanical'
        PACKAGING = 'PACKAGING', 'Packaging'
        LOGISTICS = 'LOGISTICS', 'Logistics'
        SUBASSEMBLY = 'SUBASSEMBLY', 'Sub-Assembly'

    class Status(models.TextChoices):
        PREFERRED = 'PREFERRED', 'Preferred'
        ACTIVE = 'ACTIVE', 'Active'
        PROBATION = 'PROBATION', 'Probation'
        INACTIVE = 'INACTIVE', 'Inactive'

    code = models.CharField(max_length=32, unique=True)
    name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=120, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=32, blank=True)
    country = models.CharField(max_length=100, blank=True)
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.RAW_MATERIAL, db_index=True)
    lead_time_days = models.PositiveIntegerField(default=14)
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=Decimal('4.00'),
        validators=[MinValueValidator(0), MaxValueValidator(5)],
    )
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.ACTIVE, db_index=True)
    payment_terms = models.CharField(max_length=64, default='NET-30')
    is_iso_certified = models.BooleanField(default=False)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.code} – {self.name}'


class PurchaseOrder(TimeStampedModel):
    class Status(models.TextChoices):
        DRAFT = 'DRAFT', 'Draft'
        SUBMITTED = 'SUBMITTED', 'Submitted'
        APPROVED = 'APPROVED', 'Approved'
        PARTIALLY_RECEIVED = 'PARTIALLY_RECEIVED', 'Partially Received'
        RECEIVED = 'RECEIVED', 'Received'
        CANCELLED = 'CANCELLED', 'Cancelled'

    po_number = models.CharField(max_length=40, unique=True)
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name='purchase_orders')
    project = models.ForeignKey(
        'projects.Project', on_delete=models.SET_NULL, null=True, blank=True, related_name='purchase_orders'
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='created_purchase_orders'
    )
    status = models.CharField(max_length=24, choices=Status.choices, default=Status.DRAFT, db_index=True)
    order_date = models.DateField()
    expected_delivery_date = models.DateField()
    actual_delivery_date = models.DateField(null=True, blank=True)
    currency = models.CharField(max_length=8, default='USD')
    total_amount = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal('0.00'))
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-order_date', '-created_at']

    def __str__(self):
        return f'{self.po_number} – {self.supplier.name}'


class PurchaseOrderItem(TimeStampedModel):
    purchase_order = models.ForeignKey(PurchaseOrder, on_delete=models.CASCADE, related_name='items')
    part_number = models.CharField(max_length=64, db_index=True)
    description = models.CharField(max_length=255)
    quantity_ordered = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    quantity_received = models.PositiveIntegerField(default=0)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    line_total = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal('0.00'))

    class Meta:
        ordering = ['id']

    def save(self, *args, **kwargs):
        self.line_total = Decimal(self.quantity_ordered) * self.unit_price
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.purchase_order.po_number}: {self.part_number}'


class InventoryItem(TimeStampedModel):
    sku = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=100, db_index=True)
    facility = models.ForeignKey('production.Facility', on_delete=models.PROTECT, related_name='inventory_items')
    supplier = models.ForeignKey(
        Supplier, on_delete=models.SET_NULL, null=True, blank=True, related_name='inventory_items'
    )
    unit_of_measure = models.CharField(max_length=24, default='PCS')
    quantity_on_hand = models.PositiveIntegerField(default=0)
    quantity_reserved = models.PositiveIntegerField(default=0)
    reorder_level = models.PositiveIntegerField(default=10)
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    storage_bin = models.CharField(max_length=64, blank=True)
    last_restocked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['sku']

    @property
    def quantity_available(self):
        return max(0, self.quantity_on_hand - self.quantity_reserved)

    @property
    def stock_status(self):
        if self.quantity_available == 0:
            return 'OUT_OF_STOCK'
        if self.quantity_available <= self.reorder_level:
            return 'LOW_STOCK'
        return 'IN_STOCK'

    def __str__(self):
        return f'{self.sku} – {self.name} ({self.quantity_available} avail)'


class Shipment(TimeStampedModel):
    class Direction(models.TextChoices):
        INBOUND = 'INBOUND', 'Inbound (Supplier to Facility)'
        OUTBOUND = 'OUTBOUND', 'Outbound (Facility to Customer)'

    class Status(models.TextChoices):
        PREPARING = 'PREPARING', 'Preparing'
        IN_TRANSIT = 'IN_TRANSIT', 'In Transit'
        CUSTOMS = 'CUSTOMS', 'Customs Clearance'
        DELAYED = 'DELAYED', 'Delayed'
        DELIVERED = 'DELIVERED', 'Delivered'
        RETURNED = 'RETURNED', 'Returned'

    tracking_number = models.CharField(max_length=64, unique=True)
    purchase_order = models.ForeignKey(
        PurchaseOrder, on_delete=models.SET_NULL, null=True, blank=True, related_name='shipments'
    )
    project = models.ForeignKey(
        'projects.Project', on_delete=models.SET_NULL, null=True, blank=True, related_name='shipments'
    )
    customer_org = models.ForeignKey(
        'accounts.Organization', on_delete=models.SET_NULL, null=True, blank=True, related_name='shipments'
    )
    direction = models.CharField(max_length=12, choices=Direction.choices, default=Direction.INBOUND, db_index=True)
    carrier = models.CharField(max_length=120)
    origin = models.CharField(max_length=200)
    destination = models.CharField(max_length=200)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PREPARING, db_index=True)
    shipped_date = models.DateField(null=True, blank=True)
    estimated_arrival = models.DateField(null=True, blank=True)
    actual_arrival = models.DateField(null=True, blank=True)
    weight_kg = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.tracking_number} [{self.status}]'
