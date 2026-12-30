from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AlertRuleViewSet, NotificationViewSet

router = DefaultRouter()
router.register('alert-rules', AlertRuleViewSet, basename='alert-rule')
router.register('', NotificationViewSet, basename='notification')

urlpatterns = [
    path('', include(router.urls)),
]
