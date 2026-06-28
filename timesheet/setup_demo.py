
import os, sys, django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'timesheet_project.settings')
sys.path.insert(0, os.path.dirname(__file__))
django.setup()

from django.contrib.auth.models import User
from timesheet_app.models import UserProfile, Project, TimesheetEntry
from datetime import date, timedelta
from decimal import Decimal

# ── Users ──
def make_user(username, password, first, last, role, dept='', emp=''):
    user, _ = User.objects.get_or_create(username=username)
    user.set_password(password)
    user.first_name = first
    user.last_name = last
    user.is_staff = role == 'admin'
    user.is_superuser = role == 'admin'
    user.save()
    profile, _ = UserProfile.objects.get_or_create(user=user)
    profile.role = role; profile.department = dept; profile.employee_id = emp
    profile.save()
    return user

admin = make_user('admin',    'admin123',   'Vivek',   'Nagar',   'admin',    'IT',          'EMP001')
mgr   = make_user('manager',  'mgr123',     'Priya',   'Mehra',   'manager',  'Engineering', 'EMP002')
emp   = make_user('employee', 'emp123',     'Rahul',   'Verma',   'employee', 'Engineering', 'EMP003')
emp2  = make_user('employee2','emp456',     'Sneha',   'Patel',   'employee', 'Design',      'EMP004')

# ── Projects ───────────────────────────────────────────────────────────
projects_data = [
    ('Portal Redesign',         'WEB01', 'Acme Corp',    'Full website overhaul'),
    ('Mobile App v2',           'MOB02', 'TechStart Ltd','React Native app rewrite'),
    ('Data Pipeline',           'DAT03', 'Analytics Co', 'ETL pipeline build'),
    ('Internal HR System',      'HR04',  'Internal',     'Leave and payroll module'),
    ('API Gateway Migration',   'API05', 'Acme Corp',    'Move to Kong gateway'),
]

projects = []
for name, code, client, desc in projects_data:
    p, _ = Project.objects.get_or_create(code=code, defaults={'name': name, 'client': client, 'description': desc, 'created_by': admin})
    projects.append(p)

# ── Sample Entries ──────────────────────────────────────────────────────
def add_entry(user, project, delta_days, hours, desc, status='draft'):
    d = date.today() - timedelta(days=delta_days)
    TimesheetEntry.objects.get_or_create(
        user=user, project=project, date=d,
        defaults={'hours': Decimal(str(hours)), 'description': desc, 'status': status}
    )

entries = [
    (emp, projects[0], 0, 3.5, 'Implemented new header component', 'draft'),
    (emp, projects[0], 1, 6.0, 'Completed responsive layout for homepage', 'submitted'),
    (emp, projects[1], 2, 4.0, 'Fixed crash on iOS 17', 'approved'),
    (emp, projects[1], 3, 5.5, 'Implemented push notifications', 'submitted'),
    (emp, projects[2], 4, 7.0, 'Built Spark streaming pipeline', 'approved'),
    (emp, projects[0], 5, 2.5, 'Code review and PR comments', 'approved'),
    (emp, projects[3], 6, 3.0, 'Leave management UI', 'draft'),
    (mgr, projects[0], 1, 3.0, 'Sprint planning session', 'submitted'),
    (mgr, projects[4], 2, 5.0, 'Kong gateway configuration', 'draft'),
    (mgr, projects[1], 3, 4.0, 'Architecture review with team', 'approved'),
    (emp2,projects[0], 0, 6.0, 'Figma prototype for new onboarding', 'draft'),
    (emp2,projects[1], 1, 4.5, 'App icon and splash screen design', 'submitted'),
]
for args in entries:
    add_entry(*args)

print("✓ Demo data created successfully!")
print()
print("  Accounts:")
print("    admin    / admin123  (Admin)")
print("    manager  / mgr123    (Manager)")
print("    employee / emp123    (Employee)")
print("    employee2/ emp456    (Employee)")
print()
print("  Run the server:  python manage.py runserver")
print("  Then open:       http://127.0.0.1:8000/")
