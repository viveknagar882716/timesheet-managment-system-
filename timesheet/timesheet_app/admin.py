from django.contrib import admin
from .models import Project, TimesheetEntry, UserProfile


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'client', 'is_active', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name', 'code', 'client']


@admin.register(TimesheetEntry)
class TimesheetEntryAdmin(admin.ModelAdmin):
    list_display = ['user', 'project', 'date', 'hours', 'status', 'reviewed_by']
    list_filter = ['status', 'project', 'date']
    search_fields = ['user__username', 'description']
    date_hierarchy = 'date'


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'department', 'employee_id']
    list_filter = ['role']
