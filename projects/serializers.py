from django.contrib.auth import get_user_model
from rest_framework import serializers

from common.utils import generate_code

from .models import Program, Project, ProjectActivity, ProjectMilestone
from .services import recalculate_project_progress, record_activity

User = get_user_model()


class ProgramSerializer(serializers.ModelSerializer):
    customer_org_name = serializers.CharField(source='customer_org.name', read_only=True)
    manager_email = serializers.EmailField(source='manager.email', read_only=True)
    project_count = serializers.IntegerField(source='projects.count', read_only=True)

    class Meta:
        model = Program
        fields = [
            'id', 'code', 'name', 'description', 'customer_org', 'customer_org_name',
            'manager', 'manager_email', 'status', 'start_date', 'target_end_date',
            'project_count', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
        extra_kwargs = {'code': {'required': False}}

    def validate(self, attrs):
        start = attrs.get('start_date', getattr(self.instance, 'start_date', None))
        end = attrs.get('target_end_date', getattr(self.instance, 'target_end_date', None))
        if start and end and end < start:
            raise serializers.ValidationError({'target_end_date': 'Target end date cannot precede start date.'})
        return attrs

    def create(self, validated_data):
        if not validated_data.get('code'):
            validated_data['code'] = generate_code('PRG', Program)
        return super().create(validated_data)


class ProjectMilestoneSerializer(serializers.ModelSerializer):
    owner_email = serializers.EmailField(source='owner.email', read_only=True)
    project_code = serializers.CharField(source='project.code', read_only=True)

    class Meta:
        model = ProjectMilestone
        fields = [
            'id', 'project', 'project_code', 'title', 'description', 'stage',
            'owner', 'owner_email', 'due_date', 'completed_date', 'status',
            'weight', 'completion_percent', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate(self, attrs):
        status = attrs.get('status', getattr(self.instance, 'status', None))
        pct = attrs.get('completion_percent', getattr(self.instance, 'completion_percent', 0))
        if status == ProjectMilestone.Status.COMPLETED and pct < 100:
            attrs['completion_percent'] = 100
        return attrs

    def create(self, validated_data):
        milestone = super().create(validated_data)
        recalculate_project_progress(milestone.project)
        request = self.context.get('request')
        record_activity(
            project=milestone.project,
            actor=request.user if request else None,
            action_type=ProjectActivity.ActionType.MILESTONE_UPDATE,
            summary=f'Milestone created: {milestone.title}.',
            metadata={'milestone_id': milestone.id, 'status': milestone.status},
        )
        return milestone

    def update(self, instance, validated_data):
        milestone = super().update(instance, validated_data)
        recalculate_project_progress(milestone.project)
        request = self.context.get('request')
        record_activity(
            project=milestone.project,
            actor=request.user if request else None,
            action_type=ProjectActivity.ActionType.MILESTONE_UPDATE,
            summary=f'Milestone updated: {milestone.title} ({milestone.status}).',
            metadata={'milestone_id': milestone.id, 'status': milestone.status},
        )
        return milestone


class ProjectActivitySerializer(serializers.ModelSerializer):
    actor_email = serializers.EmailField(source='actor.email', read_only=True)
    actor_name = serializers.SerializerMethodField()

    class Meta:
        model = ProjectActivity
        fields = [
            'id', 'project', 'actor', 'actor_email', 'actor_name',
            'action_type', 'summary', 'metadata', 'created_at',
        ]
        read_only_fields = ['id', 'actor', 'created_at']

    def get_actor_name(self, obj):
        if not obj.actor:
            return 'System'
        return obj.actor.get_full_name() or obj.actor.email


class ProjectSerializer(serializers.ModelSerializer):
    program_name = serializers.CharField(source='program.name', read_only=True)
    customer_org_name = serializers.CharField(source='customer_org.name', read_only=True)
    project_manager_email = serializers.EmailField(source='project_manager.email', read_only=True)
    team_members = serializers.PrimaryKeyRelatedField(
        many=True, queryset=User.objects.all(), required=False
    )
    milestone_count = serializers.IntegerField(source='milestones.count', read_only=True)
    budget_utilization_percent = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = [
            'id', 'program', 'program_name', 'customer_org', 'customer_org_name',
            'code', 'name', 'description', 'stage', 'health_status', 'priority',
            'progress_percent', 'project_manager', 'project_manager_email',
            'team_members', 'start_date', 'target_date', 'actual_end_date',
            'budget', 'spent_budget', 'budget_utilization_percent',
            'milestone_count', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
        extra_kwargs = {
            'code': {'required': False},
            'customer_org': {'required': False},
        }

    def get_budget_utilization_percent(self, obj):
        if obj.budget and obj.budget > 0:
            return round(float(obj.spent_budget / obj.budget) * 100, 2)
        return 0.0

    def validate(self, attrs):
        start = attrs.get('start_date', getattr(self.instance, 'start_date', None))
        target = attrs.get('target_date', getattr(self.instance, 'target_date', None))
        if start and target and target < start:
            raise serializers.ValidationError({'target_date': 'Target date cannot precede start date.'})
        program = attrs.get('program', getattr(self.instance, 'program', None))
        if not attrs.get('customer_org') and program and not self.instance:
            attrs['customer_org'] = program.customer_org
        if attrs.get('spent_budget', 0) < 0 or attrs.get('budget', 0) < 0:
            raise serializers.ValidationError('Budget values cannot be negative.')
        return attrs

    def create(self, validated_data):
        if not validated_data.get('code'):
            validated_data['code'] = generate_code('PRJ', Project)
        team = validated_data.pop('team_members', [])
        project = super().create(validated_data)
        if team:
            project.team_members.set(team)
        request = self.context.get('request')
        record_activity(
            project=project,
            actor=request.user if request else None,
            action_type=ProjectActivity.ActionType.CREATED,
            summary=f'Project {project.code} created in {project.stage} stage.',
        )
        return project

    def update(self, instance, validated_data):
        old_health = instance.health_status
        old_stage = instance.stage
        team = validated_data.pop('team_members', None)
        project = super().update(instance, validated_data)
        if team is not None:
            project.team_members.set(team)
        request = self.context.get('request')
        actor = request.user if request else None
        if old_health != project.health_status:
            record_activity(
                project, actor, ProjectActivity.ActionType.HEALTH_CHANGE,
                f'Health changed from {old_health} to {project.health_status}.',
                {'from_health': old_health, 'to_health': project.health_status},
            )
        if old_stage != project.stage:
            record_activity(
                project, actor, ProjectActivity.ActionType.STAGE_CHANGE,
                f'Stage changed from {old_stage} to {project.stage}.',
                {'from_stage': old_stage, 'to_stage': project.stage},
            )
        if old_health == project.health_status and old_stage == project.stage:
            record_activity(
                project, actor, ProjectActivity.ActionType.UPDATED,
                f'Project {project.code} details updated.',
            )
        return project


class ProjectStageTransitionSerializer(serializers.Serializer):
    stage = serializers.ChoiceField(choices=Project.Stage.choices)
    note = serializers.CharField(required=False, allow_blank=True, default='')


class ProjectNoteSerializer(serializers.Serializer):
    summary = serializers.CharField(max_length=255)
    metadata = serializers.JSONField(required=False, default=dict)
