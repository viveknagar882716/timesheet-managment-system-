# TimeTrack – Timesheet Management System

A full-stack timesheet management system built with **Django** (backend) and **HTML/CSS/JS** (frontend).

## Features

| Feature | Details |
|---------|---------|
| 🔐 Auth | Login/logout with role-based access (Employee / Manager / Admin) |
| ⏱ Log Time | Create, edit, delete timesheet entries with project, date, hours, description |
| 📤 Submit | Submit individual entries or bulk-submit drafts for approval |
| ✅ Approve / Reject | Managers approve or reject submitted entries with optional comments |
| 📊 Reports | Weekly/monthly/yearly charts – hours by project, daily breakdown |
| 🗂 Projects | Create and manage projects, toggle active/inactive |
| 📱 Responsive | Mobile-friendly sidebar and layout |
| 🛡 CSRF Protected | All AJAX calls include CSRF tokens |

---

## Quick Start

### 1. Install Python dependencies

```bash
cd timesheet
pip install -r requirements.txt
```

### 2. Run migrations

```bash
python manage.py migrate
```

### 3. Load demo data (users + projects + entries)

```bash
python setup_demo.py
```

### 4. Start the development server

```bash
python manage.py runserver
```

### 5. Open in browser

```
http://127.0.0.1:8000/
```

---

## Demo Accounts

| Username  | Password | Role     |
|-----------|----------|----------|
| admin     | admin123 | Admin    |
| manager   | mgr123   | Manager  |
| employee  | emp123   | Employee |
| employee2 | emp456   | Employee |

---

## Project Structure

```
timesheet/
├── manage.py
├── requirements.txt
├── setup_demo.py           ← Run once to seed demo data
├── timesheet_project/
│   ├── settings.py
│   └── urls.py
└── timesheet_app/
    ├── models.py           ← Project, TimesheetEntry, UserProfile
    ├── views.py            ← All views + JSON API endpoints
    ├── urls.py
    ├── admin.py
    ├── templates/timesheet/
    │   ├── base.html
    │   ├── login.html
    │   ├── dashboard.html
    │   ├── timesheet_list.html
    │   ├── approval_list.html
    │   ├── reports.html
    │   └── projects.html
    └── static/
        ├── css/main.css
        └── js/main.js
```

---

## API Endpoints

| Method | URL | Description |
|--------|-----|-------------|
| GET    | `/dashboard/` | Dashboard page |
| GET    | `/timesheets/` | My timesheet entries |
| POST   | `/timesheets/create/` | Create new entry (JSON) |
| PUT    | `/timesheets/<id>/update/` | Update entry |
| DELETE | `/timesheets/<id>/delete/` | Delete entry |
| POST   | `/timesheets/<id>/submit/` | Submit entry for approval |
| POST   | `/timesheets/submit-bulk/` | Bulk submit draft entries |
| GET    | `/approvals/` | Pending approvals (manager only) |
| POST   | `/approvals/<id>/` | Approve or reject entry |
| GET    | `/reports/` | Reports page |
| GET    | `/reports/data/?period=week|month|year` | Reports JSON data |
| GET    | `/projects/` | Projects list |
| POST   | `/projects/create/` | Create project |
| POST   | `/projects/<id>/toggle/` | Toggle active/inactive |
| GET    | `/api/projects/` | Projects JSON |
| GET    | `/api/entries/` | Entries JSON |
| GET    | `/admin/` | Django admin panel |

---

## Production Deployment Notes

1. Set `DEBUG = False` in `settings.py`
2. Set a strong `SECRET_KEY` via environment variable
3. Configure `ALLOWED_HOSTS` with your domain
4. Run `python manage.py collectstatic`
5. Use a production WSGI server (gunicorn, uwsgi)
6. Use PostgreSQL for the database in production
 Demo accounts:
      admin / admin123 &nbsp;|&nbsp; manager / mgr123 &nbsp;|&nbsp; employee / emp123
    