# Bella Vista Salon Prototype

Bella Vista Salon is a Flask and SQLite prototype for browsing salon services,
requesting appointments, and managing the salon workflow.

## Option B: Appointment booker

Clients can browse active services with prices and durations, request an appointment,
and see their own bookings. Staff can manage the calendar, update appointment
statuses, and add, edit, or deactivate services. The booking form rejects duplicate
slots. Accounts use hashed passwords and separate client and staff permissions.

## Live site

The PythonAnywhere URL will be added once deployment is verified.

## Run locally

```bash
git clone https://github.com/swastikapoudel-boop/EGN475-Bella-Vista-Salon.git
cd EGN475-Bella-Vista-Salon
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m flask --app app init-db
python -m flask --app app run --debug
```

Open `http://127.0.0.1:5000` in a browser.

Run the test suite with `python -m pytest -v`.

## Demo accounts

On a fresh local database, use the seeded test staff account (`staff` /
`salonstaff`). Use Register to create a separate client demo account with a
test-only password. For a public classroom demo, use sample appointments and
fictional contact details.

## Screenshots

Capture Services, the booking form, My Appointments, and the staff calendar
with status buttons from the verified deployment.

## AI assistance

AI helped organize the deployment documentation and the final demo flow.
The local pytest suite was run to check the current prototype.

## Known limitations and next steps

The prototype uses one shared salon calendar. A future version could support
separate stylist schedules and make the calendar easier to use on narrow screens.

## Validation and workflow details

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
- `/appointments` - client appointment history or staff calendar, depending on role
- `/staff/services` - service creation, editing, and deletion
