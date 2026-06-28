import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'timesheet_project.settings')
sys.path.insert(0, os.path.dirname(__file__))
django.setup()

from django.contrib.auth.models import User
from timesheet_app.models import UserProfile, Project, TimesheetEntry
from datetime import date, timedelta
from decimal import Decimal

# Tables banao agar nahi hain
from django.db import connection
tables = connection.introspection.table_names()
if 'timesheet_app_userprofile' not in tables:
    from django.core.management import call_command
    call_command('migrate', '--run-syncdb')

def make_user(username, password, first, last, role, dept='', emp=''):
    if User.objects.filter(username=username).exists():
        print(f"User {username} already exists, skipping...")
        return User.objects.get(username=username)
    user = User.objects.create_user(username, password=password)
    user.first_name = first
    user.last_name = last
    user.is_staff = role in ('admin', 'manager')
    user.is_superuser = role == 'admin'
    user.save()
    UserProfile.objects.get_or_create(
        user=user,
        defaults={'role': role, 'department': dept, 'employee_id': emp}
    )
    print(f"Created user: {username}")
    return user

admin = make_user('admin',     'admin123', 'Vivek',  'Nagar', 'admin',    'IT',          'EMP001')
mgr   = make_user('manager',   'mgr123',   'Priya',  'Mehra', 'manager',  'Engineering', 'EMP002')
emp   = make_user('employee',  'emp123',   'Rahul',  'Verma', 'employee', 'Engineering', 'EMP003')
emp2  = make_user('employee2', 'emp456',   'Sneha',  'Patel', 'employee', 'Design',      'EMP004')

projects_data = [
    ('Portal Redesign',       'WEB01', 'Acme Corp',    'Full website overhaul'),
    ('Mobile App v2',         'MOB02', 'TechStart Ltd','React Native app rewrite'),
    ('Data Pipeline',         'DAT03', 'Analytics Co', 'ETL pipeline build'),
    ('Internal HR System',    'HR04',  'Internal',     'Leave and payroll module'),
    ('API Gateway Migration', 'API05', 'Acme Corp',    'Move to Kong gateway'),
]

projects = []
for name, code, client, desc in projects_data:
    p, _ = Project.objects.get_or_create(
        code=code,
        defaults={'name': name, 'client': client, 'description': desc, 'created_by': admin}
    )
    projects.append(p)
    print(f"Project: {code}")

print("✓ Demo data created successfully!")
