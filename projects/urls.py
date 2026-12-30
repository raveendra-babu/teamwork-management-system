from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ProgramViewSet,
    ProjectActivityViewSet,
    ProjectMilestoneViewSet,
    ProjectViewSet,
)

router = DefaultRouter()
router.register('programs', ProgramViewSet, basename='program')
router.register('milestones', ProjectMilestoneViewSet, basename='project-milestone')
router.register('activities', ProjectActivityViewSet, basename='project-activity')
router.register('', ProjectViewSet, basename='project')

urlpatterns = [
    path('', include(router.urls)),
]
