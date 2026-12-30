from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from common.permissions import IsAdminRole, IsInternalUser

from .models import AlertRule, Notification
from .serializers import AlertRuleSerializer, NotificationSerializer
from .services import generate_system_alerts


class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['notification_type', 'severity', 'is_read']
    search_fields = ['title', 'message', 'related_model']
    ordering_fields = ['created_at', 'severity', 'is_read']

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Notification.objects.none()
        user = self.request.user
        if user.is_superuser and self.request.query_params.get('all') == 'true':
            return Notification.objects.select_related('recipient').all()
        return Notification.objects.filter(recipient=user).select_related('recipient')

    @action(detail=False, methods=['get'], url_path='unread-count')
    def unread_count(self, request):
        count = Notification.objects.filter(recipient=request.user, is_read=False).count()
        return Response({'unread_count': count})

    @action(detail=True, methods=['post'], url_path='mark-read')
    def mark_read(self, request, pk=None):
        notification = self.get_object()
        if not notification.is_read:
            notification.is_read = True
            notification.read_at = timezone.now()
            notification.save(update_fields=['is_read', 'read_at', 'updated_at'])
        return Response(NotificationSerializer(notification).data)

    @action(detail=False, methods=['post'], url_path='mark-all-read')
    def mark_all_read(self, request):
        updated = Notification.objects.filter(recipient=request.user, is_read=False).update(
            is_read=True, read_at=timezone.now()
        )
        return Response({'marked_read': updated})

    @action(detail=False, methods=['post'], url_path='generate-alerts', permission_classes=[IsInternalUser])
    def generate_alerts(self, request):
        days = request.data.get('cert_expiry_days')
        if days is not None:
            try:
                days = int(days)
            except (TypeError, ValueError):
                return Response({'detail': 'cert_expiry_days must be an integer.'}, status=status.HTTP_400_BAD_REQUEST)
        summary = generate_system_alerts(cert_expiry_days=days)
        return Response({'generated': summary})


class AlertRuleViewSet(viewsets.ModelViewSet):
    queryset = AlertRule.objects.all()
    serializer_class = AlertRuleSerializer
    permission_classes = [IsAdminRole]
    filterset_fields = ['notification_type', 'is_active']
    search_fields = ['name', 'description']
