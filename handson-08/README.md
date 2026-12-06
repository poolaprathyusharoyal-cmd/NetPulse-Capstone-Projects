# NetPulse: Django Fundamentals and Admin

NetPulse is an independent Django application for tracking network infrastructure. It uses Django's built-in Admin for device CRUD and a server-rendered dashboard and inventory for reviewing, searching, and filtering devices. It does not depend on earlier hands-on projects or databases.

## Business Scenario

Network operations staff need one inventory of routers, switches, and servers across multiple sites. NetPulse records each device's identifier, name, type, IP address, operational status, location, and registration time. Administrators manage records in Django Admin; staff can review the live inventory in the dashboard.

## Technology

- Python 3.11+
- Django 5.2 LTS
- Django ORM and the project's own SQLite database
- Django Admin, views, URL routing, and templates
- HTML and plain CSS
- Django's built-in `TestCase` test framework

## Project Structure

```text
handson-08/
├── manage.py
├── requirements.txt
├── README.md
├── .gitignore
├── db.sqlite3                 # Created locally; ignored by Git
├── netpulse_django/           # Project configuration
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
└── devices/                   # Network device feature app
    ├── admin.py
    ├── apps.py
    ├── models.py
    ├── tests.py
    ├── views.py
    ├── urls.py
    ├── migrations/
    ├── management/commands/seed_devices.py
    ├── static/devices/site.css
    └── templates/devices/
        ├── base.html
        ├── dashboard.html
        └── device_list.html
```

The **project** (`netpulse_django`) is the complete application's configuration: settings, root URL dispatch, and ASGI/WSGI entry points. The **app** (`devices`) is a reusable functional module that owns the device model, Admin configuration, views, templates, tests, and seed command.

## Setup (Windows PowerShell)

Run these commands from the `Capstone-Projects/handson-08` directory. Python 3.11 or newer must be installed.

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py check
```

If PowerShell prevents environment activation, use the execution-policy instructions provided by your administrator, or call `.venv\Scripts\python.exe` directly. The virtual environment and SQLite database are excluded from Git.

## Model and Migrations

`devices.models.Device` contains only the requested fields:

| Field | Django field | Rules |
| --- | --- | --- |
| `device_id` | `CharField` | Unique, max 20 characters |
| `device_name` | `CharField` | Required, max 100 characters |
| `device_type` | `CharField` | `Router`, `Switch`, or `Server` choice |
| `ip_address` | `GenericIPAddressField` | Valid IPv4 or IPv6 address |
| `status` | `CharField` | `Online` or `Offline`; defaults to `Online` |
| `location` | `CharField` | Required, max 100 characters |
| `created_at` | `DateTimeField` | Set automatically at creation |

A **migration** is a versioned description of a database schema change. `makemigrations` compares model definitions with migration history and writes migration files. `migrate` applies those changes to the configured database. The Django ORM translates Python model operations into SQL for this project's SQLite database; application code does not manipulate SQLite files directly.

```powershell
python manage.py makemigrations
python manage.py migrate
python manage.py makemigrations --check --dry-run
python manage.py showmigrations devices
```

The initial migration is `devices/migrations/0001_initial.py`.

## Django Admin

`Device` is registered with columns for ID, name, type, IP address, status, location, and creation time. Admin search covers ID, name, and IP address; filters cover type, status, and location; records are ordered by device ID. Django Admin supplies add, view, edit, delete, search, and filter operations, so there is no duplicate custom CRUD interface.

Create an administrator interactively; choose credentials locally and never commit them:

```powershell
python manage.py createsuperuser
```

## Routes

| URL | Page |
| --- | --- |
| `/` | Dashboard with live summary counts and a short device preview |
| `/devices/` | Searchable and filterable full inventory |
| `/admin/` | Django Admin |

The inventory's **Add device** links reverse the actual `admin:devices_device_add` route. Django redirects users who are not authenticated to its Admin login page.

## MTV Request Flow

```text
Browser request
    -> URL dispatcher selects a route
    -> View handles the request
    -> Model/ORM queries SQLite
    -> View places results in template context
    -> Django template renders HTML
    -> HTML response returns to the browser
```

- **Model:** defines the device data structure and database constraints.
- **Template:** defines the HTML presentation; `base.html` supplies shared layout, and the pages use `{% extends %}`, `{% block %}`, `{% for %}`, `{% if %}`, and `{{ variable }}`.
- **View:** applies request logic, queries the model, and sends context to a template.
- **URL:** maps a named route to the appropriate view; templates use `{% url %}` for internal navigation.
- **ORM:** expresses database reads and writes as Python operations on model objects.

## Search and Filtering

The inventory uses GET parameters so searches can be bookmarked and shared. Search checks device name, ID, IP address, and location with case-insensitive matching. Type, status, and location filters compose with the search. Invalid choices are ignored, current selections remain visible, and the Clear link returns to the unfiltered inventory. These filters only read data; they do not update device records.

Examples: `/devices/?q=router`, `/devices/?status=Offline`, and `/devices/?type=Router&status=Online&location=Chennai`.

## Seed Data

Run `python manage.py seed_devices` to add exactly 15 predefined samples: 5 routers, 5 switches, 5 servers, 11 online, 4 offline, and 5 locations (Chennai, Bengaluru, Hyderabad, Coimbatore, and Mumbai). A fresh database has 15 devices after the first run. A second run creates 0 and reports 15 existing.

The command uses `get_or_create(device_id=..., defaults=...)`. Existing records with those IDs are left unchanged, including manually edited records. Other records are not deleted or reset. With extra learner records, the current total may be greater than 15.

## ORM Examples

Start the Django shell with `python manage.py shell`, then run:

```python
from devices.models import Device

Device.objects.all()  # Retrieve all devices
Device.objects.count()  # Count devices
Device.objects.filter(status="Online")  # Online devices
Device.objects.filter(status="Offline")  # Offline devices
Device.objects.filter(device_type="Router")  # Routers
Device.objects.filter(location="Chennai")  # Devices at Chennai
Device.objects.filter(device_name__icontains="router")  # Case-insensitive name search
```

The ORM turns each queryset into a database query when it is evaluated, then returns `Device` model objects. These Python operations use the current Django database configuration, which points only to this project's `db.sqlite3`.

## Tests and Validation

Tests use Django's isolated test database; they do not run destructive operations against the learner's normal database.

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py showmigrations devices
python manage.py test
```

Coverage includes model constraints and choices, Admin registration and login redirect, empty and populated dashboard counts, inventory rendering, each search field, no results, status/type/location filters, combined filters, and clearing filters.

## Start the Application

```powershell
python manage.py runserver 127.0.0.1:8085
```

Open `http://127.0.0.1:8085/`, `http://127.0.0.1:8085/devices/`, or `http://127.0.0.1:8085/admin/`. Use the superuser created locally to sign in to Admin.

## Evidence Checklist

Save genuine browser and terminal captures under `evidence/handson-08/`. Do not include passwords or other credentials.

- Admin: `01_django_admin_login.png`, `02_django_admin_devices.png`, `03_django_admin_device_list.png`, `04_django_admin_add_device.png`, `05_django_admin_search_filter.png`
- Dashboard and inventory: `06_dashboard_empty_state.png`, `07_dashboard_initial.png`, `08_dashboard_summary_cards.png`, `09_device_inventory.png`, `10_device_search_results.png`, `11_online_status_filter.png`, `12_offline_status_filter.png`, `13_router_type_filter.png`, `14_combined_filters.png`, `15_add_device_admin_link.png`
- Terminal: `16_migrations_output.png`, `17_django_system_check.png`, `18_first_seed_run.png`, `19_second_seed_run.png`, `20_orm_shell_queries.png`, `21_django_tests.png`, `22_git_commit.png`

Evidence should show actual application or command output. An empty-state capture must be taken before seeding. The local runtime database (`db.sqlite3`) and virtual environment must remain untracked.