from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from common.permissions import CustomerScopedQuerysetMixin, make_role_permission

from .models import Program, Project, ProjectActivity, ProjectMilestone
from .serializers import (
    ProgramSerializer,
    ProjectActivitySerializer,
    ProjectMilestoneSerializer,
    ProjectNoteSerializer,
    ProjectSerializer,
    ProjectStageTransitionSerializer,
)
from .services import recalculate_project_progress, record_activity, transition_project_stage

ProjectWritePermission = make_role_permission({'PROGRAM_MANAGER', 'PRODUCTION_MANAGER'})


class ProgramViewSet(CustomerScopedQuerysetMixin, viewsets.ModelViewSet):
    queryset = Program.objects.select_related('customer_org', 'manager').all()
    serializer_class = ProgramSerializer
    permission_classes = [ProjectWritePermission]
    filterset_fields = ['status', 'customer_org', 'manager']
    search_fields = ['code', 'name', 'description']
    ordering_fields = ['code', 'name', 'start_date', 'target_end_date', 'created_at']


class ProjectViewSet(CustomerScopedQuerysetMixin, viewsets.ModelViewSet):
    queryset = (
        Project.objects.select_related('program', 'customer_org', 'project_manager')
        .prefetch_related('team_members')
        .all()
    )
    serializer_class = ProjectSerializer
    permission_classes = [ProjectWritePermission]
    filterset_fields = ['program', 'customer_org', 'stage', 'health_status', 'priority', 'project_manager']
    search_fields = ['code', 'name', 'description', 'program__name']
    ordering_fields = ['code', 'name', 'progress_percent', 'target_date', 'priority', 'created_at']

    @action(detail=True, methods=['post'], url_path='transition-stage')
    def transition_stage(self, request, pk=None):
        project = self.get_object()
        serializer = ProjectStageTransitionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            transition_project_stage(
                project=project,
                new_stage=serializer.validated_data['stage'],
                actor=request.user,
                note=serializer.validated_data.get('note', ''),
            )
        except DjangoValidationError as exc:
            return Response({'detail': exc.message}, status=status.HTTP_400_BAD_REQUEST)
        return Response(ProjectSerializer(project, context={'request': request}).data)

    @action(detail=True, methods=['post'], url_path='recalculate-progress')
    def recalculate_progress(self, request, pk=None):
        project = self.get_object()
        progress = recalculate_project_progress(project)
        return Response({'project_id': project.id, 'progress_percent': progress, 'health_status': project.health_status})

    @action(detail=True, methods=['get'])
    def activities(self, request, pk=None):
        project = self.get_object()
        qs = project.activities.select_related('actor').all()
        page = self.paginate_queryset(qs)
        if page is not None:
            return self.get_paginated_response(ProjectActivitySerializer(page, many=True).data)
        return Response(ProjectActivitySerializer(qs, many=True).data)

    @action(detail=True, methods=['post'], url_path='add-note')
    def add_note(self, request, pk=None):
        project = self.get_object()
        serializer = ProjectNoteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        activity = record_activity(
            project=project,
            actor=request.user,
            action_type=ProjectActivity.ActionType.NOTE,
            summary=serializer.validated_data['summary'],
            metadata=serializer.validated_data.get('metadata', {}),
        )
        return Response(ProjectActivitySerializer(activity).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['get'])
    def milestones(self, request, pk=None):
        project = self.get_object()
        qs = project.milestones.select_related('owner').all()
        page = self.paginate_queryset(qs)
        if page is not None:
            return self.get_paginated_response(ProjectMilestoneSerializer(page, many=True).data)
        return Response(ProjectMilestoneSerializer(qs, many=True).data)


class ProjectMilestoneViewSet(CustomerScopedQuerysetMixin, viewsets.ModelViewSet):
    queryset = ProjectMilestone.objects.select_related('project', 'owner').all()
    serializer_class = ProjectMilestoneSerializer
    permission_classes = [ProjectWritePermission]
    customer_org_field = 'project__customer_org'
    filterset_fields = ['project', 'stage', 'status', 'owner']
    search_fields = ['title', 'description', 'project__code', 'project__name']
    ordering_fields = ['due_date', 'status', 'completion_percent', 'weight']


class ProjectActivityViewSet(CustomerScopedQuerysetMixin, viewsets.ReadOnlyModelViewSet):
    queryset = ProjectActivity.objects.select_related('project', 'actor').all()
    serializer_class = ProjectActivitySerializer
    customer_org_field = 'project__customer_org'
    filterset_fields = ['project', 'action_type', 'actor']
    search_fields = ['summary', 'project__code']
    ordering_fields = ['created_at']
