from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('timesheets/', views.timesheet_list, name='timesheet_list'),
    path('timesheets/create/', views.entry_create, name='entry_create'),
    path('timesheets/<int:pk>/update/', views.entry_update, name='entry_update'),
    path('timesheets/<int:pk>/delete/', views.entry_delete, name='entry_delete'),
    path('timesheets/<int:pk>/submit/', views.entry_submit, name='entry_submit'),
    path('timesheets/submit-bulk/', views.entry_submit_bulk, name='entry_submit_bulk'),
    path('approvals/', views.approval_list, name='approval_list'),
    path('approvals/<int:pk>/', views.entry_approve, name='entry_approve'),
    path('reports/', views.reports, name='reports'),
    path('reports/data/', views.reports_data, name='reports_data'),
    path('projects/', views.projects_list, name='projects_list'),
    path('projects/create/', views.project_create, name='project_create'),
    path('projects/<int:pk>/toggle/', views.project_toggle, name='project_toggle'),
    path('api/projects/', views.api_projects, name='api_projects'),
    path('api/entries/', views.api_entries, name='api_entries'),
]
