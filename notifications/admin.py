from django.contrib import admin

from .models import AlertRule, Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('title', 'notification_type', 'severity', 'recipient', 'is_read', 'created_at')
    list_filter = ('notification_type', 'severity', 'is_read')


@admin.register(AlertRule)
class AlertRuleAdmin(admin.ModelAdmin):
    list_display = ('name', 'notification_type', 'threshold_days', 'is_active')
    list_filter = ('notification_type', 'is_active')
