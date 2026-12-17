# Bella Vista Salon Prototype

Bella Vista Salon is a Flask and SQLite prototype for browsing salon services,
requesting appointments, and managing the salon workflow.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m flask --app app init-db
python -m flask --app app run --debug
```

Open `http://127.0.0.1:5000` in a browser.

## Week 5 features

- Shared server-side validation for creating and editing services
- Parameterized SQL queries
- Edit routes that return 404 for missing records
- POST-only service deletion with confirmation
- Deactivation of services that already have appointments
- Appointment date and business-hours validation
- Post, redirect, get and flash messages
- Requested, confirmed, completed, and canceled appointment workflow
- Rejection of invalid or outdated status changes

## Main pages

- `/services` - customer service list
- `/book` - appointment request form
- `/appointments` - staff appointment workflow
- `/staff/services` - service creation, editing, and deletion
