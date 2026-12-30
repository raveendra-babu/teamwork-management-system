from django.contrib import admin

from .models import Program, Project, ProjectActivity, ProjectMilestone


@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'customer_org', 'status', 'start_date', 'target_end_date')
    list_filter = ('status', 'customer_org')
    search_fields = ('code', 'name')


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'program', 'stage', 'health_status', 'priority', 'progress_percent')
    list_filter = ('stage', 'health_status', 'priority', 'customer_org')
    search_fields = ('code', 'name')


@admin.register(ProjectMilestone)
class ProjectMilestoneAdmin(admin.ModelAdmin):
    list_display = ('project', 'title', 'stage', 'status', 'due_date', 'completion_percent')
    list_filter = ('stage', 'status')


@admin.register(ProjectActivity)
class ProjectActivityAdmin(admin.ModelAdmin):
    list_display = ('project', 'action_type', 'actor', 'summary', 'created_at')
    list_filter = ('action_type',)
