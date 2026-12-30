from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.exceptions import ValidationError
from django.db import models

from common.models import TimeStampedModel


class Organization(TimeStampedModel):
    """Represents either internal Nexgile entity or an external customer organization."""

    class OrgType(models.TextChoices):
        INTERNAL = 'INTERNAL', 'Internal'
        CUSTOMER = 'CUSTOMER', 'Customer'

    code = models.CharField(max_length=32, unique=True)
    name = models.CharField(max_length=200)
    org_type = models.CharField(max_length=16, choices=OrgType.choices, default=OrgType.CUSTOMER)
    industry = models.CharField(max_length=120, blank=True)
    contact_email = models.EmailField(blank=True)
    phone = models.CharField(max_length=32, blank=True)
    address = models.TextField(blank=True)
    country = models.CharField(max_length=100, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.code})'


class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('An email address is required.')
        email = self.normalize_email(email)
        extra_fields.setdefault('username', email.split('@')[0])
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('role', User.Role.ADMIN)
        extra_fields.setdefault('user_type', User.UserType.INTERNAL)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    """Custom FactoryIQ user model with email login, role, and customer/internal separation."""

    class UserType(models.TextChoices):
        INTERNAL = 'INTERNAL', 'Internal Staff'
        CUSTOMER = 'CUSTOMER', 'Customer Portal User'

    class Role(models.TextChoices):
        ADMIN = 'ADMIN', 'System Administrator'
        PROGRAM_MANAGER = 'PROGRAM_MANAGER', 'Program Manager'
        PRODUCTION_MANAGER = 'PRODUCTION_MANAGER', 'Production Manager'
        QUALITY_ENGINEER = 'QUALITY_ENGINEER', 'Quality Engineer'
        SUPPLY_CHAIN_MANAGER = 'SUPPLY_CHAIN_MANAGER', 'Supply Chain Manager'
        SUPPORT_ENGINEER = 'SUPPORT_ENGINEER', 'After-Sales Support Engineer'
        DOCUMENT_CONTROLLER = 'DOCUMENT_CONTROLLER', 'Document Controller'
        CUSTOMER_ADMIN = 'CUSTOMER_ADMIN', 'Customer Administrator'
        CUSTOMER_VIEWER = 'CUSTOMER_VIEWER', 'Customer Viewer'

    INTERNAL_ROLE_SET = {
        Role.ADMIN,
        Role.PROGRAM_MANAGER,
        Role.PRODUCTION_MANAGER,
        Role.QUALITY_ENGINEER,
        Role.SUPPLY_CHAIN_MANAGER,
        Role.SUPPORT_ENGINEER,
        Role.DOCUMENT_CONTROLLER,
    }
    CUSTOMER_ROLE_SET = {
        Role.CUSTOMER_ADMIN,
        Role.CUSTOMER_VIEWER,
    }

    email = models.EmailField(unique=True)
    username = models.CharField(max_length=150, unique=True)
    user_type = models.CharField(
        max_length=16, choices=UserType.choices, default=UserType.CUSTOMER, db_index=True
    )
    role = models.CharField(
        max_length=32, choices=Role.choices, default=Role.CUSTOMER_VIEWER, db_index=True
    )
    organization = models.ForeignKey(
        Organization,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users',
    )
    phone = models.CharField(max_length=32, blank=True)
    department = models.CharField(max_length=100, blank=True)
    job_title = models.CharField(max_length=100, blank=True)
    employee_id = models.CharField(max_length=40, blank=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    objects = UserManager()

    class Meta:
        ordering = ['email']

    def clean(self):
        super().clean()
        if self.role in self.CUSTOMER_ROLE_SET and self.user_type != self.UserType.CUSTOMER:
            raise ValidationError({'user_type': 'Customer roles must have user_type set to CUSTOMER.'})
        if self.role in self.INTERNAL_ROLE_SET and self.user_type != self.UserType.INTERNAL:
            raise ValidationError({'user_type': 'Internal roles must have user_type set to INTERNAL.'})

    @property
    def is_internal(self):
        return self.user_type == self.UserType.INTERNAL or self.is_superuser

    @property
    def is_customer(self):
        return self.user_type == self.UserType.CUSTOMER and not self.is_superuser

    def __str__(self):
        return f'{self.get_full_name() or self.email} [{self.role}]'


class UserProfile(TimeStampedModel):
    """Extended preferences for a user account."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    timezone = models.CharField(max_length=64, default='UTC')
    receive_email_alerts = models.BooleanField(default=True)
    avatar_url = models.URLField(blank=True)
    bio = models.TextField(blank=True)

    def __str__(self):
        return f'Profile({self.user.email})'
