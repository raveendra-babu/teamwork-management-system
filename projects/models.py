from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from common.models import TimeStampedModel


class Program(TimeStampedModel):
    class Status(models.TextChoices):
        ACTIVE = 'ACTIVE', 'Active'
        ON_HOLD = 'ON_HOLD', 'On Hold'
        COMPLETED = 'COMPLETED', 'Completed'
        CANCELLED = 'CANCELLED', 'Cancelled'

    code = models.CharField(max_length=40, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    customer_org = models.ForeignKey(
        'accounts.Organization',
        on_delete=models.CASCADE,
        related_name='programs',
    )
    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='managed_programs',
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE, db_index=True)
    start_date = models.DateField()
    target_end_date = models.DateField()

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.code} – {self.name}'


class Project(TimeStampedModel):
    class Stage(models.TextChoices):
        R_AND_D = 'R_AND_D', 'R&D'
        NPI = 'NPI', 'New Product Introduction (NPI)'
        PRODUCTION = 'PRODUCTION', 'Production'

    class HealthStatus(models.TextChoices):
        ON_TRACK = 'ON_TRACK', 'On Track'
        AT_RISK = 'AT_RISK', 'At Risk'
        DELAYED = 'DELAYED', 'Delayed'
        CRITICAL = 'CRITICAL', 'Critical'
        COMPLETED = 'COMPLETED', 'Completed'

    class Priority(models.TextChoices):
        LOW = 'LOW', 'Low'
        MEDIUM = 'MEDIUM', 'Medium'
        HIGH = 'HIGH', 'High'
        CRITICAL = 'CRITICAL', 'Critical'

    program = models.ForeignKey(Program, on_delete=models.CASCADE, related_name='projects')
    customer_org = models.ForeignKey(
        'accounts.Organization',
        on_delete=models.CASCADE,
        related_name='projects',
    )
    code = models.CharField(max_length=40, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    stage = models.CharField(max_length=20, choices=Stage.choices, default=Stage.R_AND_D, db_index=True)
    health_status = models.CharField(
        max_length=20, choices=HealthStatus.choices, default=HealthStatus.ON_TRACK, db_index=True
    )
    priority = models.CharField(max_length=16, choices=Priority.choices, default=Priority.MEDIUM, db_index=True)
    progress_percent = models.PositiveSmallIntegerField(
        default=0, validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    project_manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='managed_projects',
    )
    team_members = models.ManyToManyField(
        settings.AUTH_USER_MODEL, blank=True, related_name='project_memberships'
    )
    start_date = models.DateField()
    target_date = models.DateField()
    actual_end_date = models.DateField(null=True, blank=True)
    budget = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    spent_budget = models.DecimalField(max_digits=14, decimal_places=2, default=0)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.code} – {self.name} ({self.stage})'


class ProjectMilestone(TimeStampedModel):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
        COMPLETED = 'COMPLETED', 'Completed'
        DELAYED = 'DELAYED', 'Delayed'

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='milestones')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    stage = models.CharField(max_length=20, choices=Project.Stage.choices, default=Project.Stage.R_AND_D)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='owned_milestones',
    )
    due_date = models.DateField()
    completed_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True)
    weight = models.PositiveSmallIntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(100)])
    completion_percent = models.PositiveSmallIntegerField(
        default=0, validators=[MinValueValidator(0), MaxValueValidator(100)]
    )

    class Meta:
        ordering = ['due_date', 'id']

    def __str__(self):
        return f'{self.project.code} – {self.title}'


class ProjectActivity(models.Model):
    class ActionType(models.TextChoices):
        CREATED = 'CREATED', 'Created'
        UPDATED = 'UPDATED', 'Updated'
        STAGE_CHANGE = 'STAGE_CHANGE', 'Stage Changed'
        HEALTH_CHANGE = 'HEALTH_CHANGE', 'Health Changed'
        MILESTONE_UPDATE = 'MILESTONE_UPDATE', 'Milestone Updated'
        TEAM_UPDATE = 'TEAM_UPDATE', 'Team Updated'
        NOTE = 'NOTE', 'Note Added'

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='activities')
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='project_activities',
    )
    action_type = models.CharField(max_length=24, choices=ActionType.choices, db_index=True)
    summary = models.CharField(max_length=255)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Project activities'

    def __str__(self):
        return f'{self.project.code}: {self.action_type} – {self.summary}'
