from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import Project, ProjectActivity, ProjectMilestone

ALLOWED_STAGE_TRANSITIONS = {
    Project.Stage.R_AND_D: {Project.Stage.NPI},
    Project.Stage.NPI: {Project.Stage.R_AND_D, Project.Stage.PRODUCTION},
    Project.Stage.PRODUCTION: {Project.Stage.NPI},
}


def record_activity(project, actor, action_type, summary, metadata=None):
    return ProjectActivity.objects.create(
        project=project,
        actor=actor,
        action_type=action_type,
        summary=summary,
        metadata=metadata or {},
    )


@transaction.atomic
def recalculate_project_progress(project):
    """Calculate weighted progress percentage from project milestones."""
    milestones = list(project.milestones.all())
    if not milestones:
        return project.progress_percent

    total_weight = sum(m.weight for m in milestones)
    weighted_sum = sum(
        (100 if m.status == ProjectMilestone.Status.COMPLETED else m.completion_percent) * m.weight
        for m in milestones
    )
    new_progress = round(weighted_sum / total_weight) if total_weight > 0 else 0
    project.progress_percent = min(100, max(0, new_progress))
    if project.progress_percent == 100 and project.health_status != Project.HealthStatus.COMPLETED:
        project.health_status = Project.HealthStatus.COMPLETED
        project.actual_end_date = project.actual_end_date or timezone.now().date()
    project.save(update_fields=['progress_percent', 'health_status', 'actual_end_date', 'updated_at'])
    return project.progress_percent


@transaction.atomic
def transition_project_stage(project, new_stage, actor, note=''):
    if new_stage == project.stage:
        return project
    allowed = ALLOWED_STAGE_TRANSITIONS.get(project.stage, set())
    if new_stage not in allowed:
        raise ValidationError(
            f'Invalid stage transition from {project.stage} to {new_stage}.'
        )
    old_stage = project.stage
    project.stage = new_stage
    project.save(update_fields=['stage', 'updated_at'])
    record_activity(
        project=project,
        actor=actor,
        action_type=ProjectActivity.ActionType.STAGE_CHANGE,
        summary=f'Stage transitioned from {old_stage} to {new_stage}.',
        metadata={'from_stage': old_stage, 'to_stage': new_stage, 'note': note},
    )
    return project
