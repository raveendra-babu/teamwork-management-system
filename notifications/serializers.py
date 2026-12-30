from rest_framework import serializers

from .models import AlertRule, Notification


class NotificationSerializer(serializers.ModelSerializer):
    recipient_email = serializers.EmailField(source='recipient.email', read_only=True)

    class Meta:
        model = Notification
        fields = [
            'id', 'recipient', 'recipient_email', 'notification_type', 'severity',
            'title', 'message', 'related_model', 'related_object_id',
            'is_read', 'read_at', 'created_at',
        ]
        read_only_fields = ['id', 'read_at', 'created_at']


class AlertRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlertRule
        fields = [
            'id', 'name', 'notification_type', 'threshold_days',
            'target_roles', 'is_active', 'description', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
