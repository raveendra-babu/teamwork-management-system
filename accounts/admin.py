from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Organization, User, UserProfile


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'org_type', 'country', 'is_active')
    list_filter = ('org_type', 'is_active', 'country')
    search_fields = ('code', 'name', 'contact_email')


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('email', 'username', 'user_type', 'role', 'organization', 'is_active')
    list_filter = ('user_type', 'role', 'is_active', 'is_verified')
    search_fields = ('email', 'username', 'first_name', 'last_name')
    fieldsets = BaseUserAdmin.fieldsets + (
        (
            'FactoryIQ',
            {'fields': ('user_type', 'role', 'organization', 'phone', 'department', 'job_title', 'employee_id', 'is_verified')},
        ),
    )


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'timezone', 'receive_email_alerts')
