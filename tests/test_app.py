from datetime import date, timedelta

from app import get_db
from conftest import login


def valid_booking():
    """Return valid form data that tests can change when needed."""
    return {
        "client_name": "Swastika Poudel",
        "email": "swastika@example.com",
        "service_id": "1",
        "appointment_date": (date.today() + timedelta(days=30)).isoformat(),
        "appointment_time": "10:00",
    }


def test_home_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Bella Vista Salon" in response.data


def test_services_page_loads(client):
    response = client.get("/services")
    assert response.status_code == 200
    assert b"Women&#39;s Haircut" in response.data


def test_client_can_book_appointment(app, client):
    login(client)
    response = client.post("/book", data=valid_booking())

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/appointments")

    with app.app_context():
        saved = get_db().execute(
            "SELECT client_name FROM appointments"
        ).fetchone()
        assert saved["client_name"] == "Swastika Poudel"


def test_staff_can_open_calendar(client):
    login(client, "staff", "staffpass")
    response = client.get("/appointments")

    assert response.status_code == 200
    assert b"Staff Calendar" in response.data


# EDGE CASE (mine): spaces should not count as a real client name.
def test_blank_client_name_is_rejected(app, client):
    login(client)
    form = valid_booking()
    form["client_name"] = "   "

    response = client.post("/book", data=form, follow_redirects=True)

    assert b"Your name is required." in response.data
    with app.app_context():
        count = get_db().execute("SELECT COUNT(*) FROM appointments").fetchone()[0]
        assert count == 0


# EDGE CASE (mine): an appointment cannot be booked for a date that has passed.
def test_past_date_is_rejected(app, client):
    login(client)
    form = valid_booking()
    form["appointment_date"] = (date.today() - timedelta(days=1)).isoformat()

    response = client.post("/book", data=form, follow_redirects=True)

    assert b"Appointment date cannot be in the past." in response.data
    with app.app_context():
        count = get_db().execute("SELECT COUNT(*) FROM appointments").fetchone()[0]
        assert count == 0


# EDGE CASE (mine): a client must not be allowed to open staff-only pages.
def test_client_cannot_open_staff_services(client):
    login(client)
    response = client.get("/staff/services")

    assert response.status_code == 403
    assert b"403 - Staff Only" in response.data


# EDGE CASE (mine): a canceled appointment cannot return to confirmed.
def test_canceled_appointment_cannot_be_confirmed(app, client):
    with app.app_context():
        db = get_db()
        user_id = db.execute(
            "SELECT id FROM users WHERE username = 'client'"
        ).fetchone()[0]
        db.execute(
            """
            INSERT INTO appointments (
                client_name, email, service_id, appointment_date,
                appointment_time, status, user_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                "Swastika Poudel",
                "swastika@example.com",
                1,
                (date.today() + timedelta(days=30)).isoformat(),
                "10:00",
                "canceled",
                user_id,
            ),
        )
        db.commit()
        appointment_id = db.execute(
            "SELECT id FROM appointments"
        ).fetchone()[0]

    login(client, "staff", "staffpass")
    response = client.post(
        f"/appointments/{appointment_id}/status",
        data={"status": "confirmed"},
        follow_redirects=True,
    )

    assert b"That status change is not allowed." in response.data
    with app.app_context():
        status = get_db().execute(
            "SELECT status FROM appointments WHERE id = ?",
            (appointment_id,),
        ).fetchone()[0]
        assert status == "canceled"


# EDGE CASE (mine): a logged-out visitor cannot submit a booking.
def test_logged_out_booking_redirects_to_login(app, client):
    response = client.post("/book", data=valid_booking())

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")
    with app.app_context():
        count = get_db().execute("SELECT COUNT(*) FROM appointments").fetchone()[0]
        assert count == 0


# REGRESSION BUG #1: the same date and time cannot be booked twice.
def test_duplicate_appointment_slot_is_rejected(app, client):
    login(client)
    form = valid_booking()

    first = client.post("/book", data=form)
    second = client.post("/book", data=form, follow_redirects=True)

    assert first.status_code == 302
    assert b"That appointment time is already taken." in second.data
    with app.app_context():
        count = get_db().execute("SELECT COUNT(*) FROM appointments").fetchone()[0]
        assert count == 1


# REGRESSION BUG #2: very long names should not be stored in appointments.
def test_very_long_client_name_is_rejected(app, client):
    login(client)
    form = valid_booking()
    form["client_name"] = "S" * 500

    response = client.post("/book", data=form, follow_redirects=True)

    assert b"Your name must be 100 characters or fewer." in response.data
    with app.app_context():
        count = get_db().execute("SELECT COUNT(*) FROM appointments").fetchone()[0]
        assert count == 0


# REGRESSION BUG #3: an at-sign by itself is not a valid email address.
def test_invalid_email_shape_is_rejected(app, client):
    login(client)
    form = valid_booking()
    form["email"] = "@"

    response = client.post("/book", data=form, follow_redirects=True)

    assert b"Enter a valid email address." in response.data
    with app.app_context():
        count = get_db().execute("SELECT COUNT(*) FROM appointments").fetchone()[0]
        assert count == 0


# REGRESSION BUG #4: extremely long usernames should not create accounts.
def test_very_long_registration_username_is_rejected(app, client):
    response = client.post(
        "/register",
        data={"username": "u" * 500, "password": "password123"},
        follow_redirects=True,
    )

    assert b"Username must be 50 characters or fewer." in response.data
    with app.app_context():
        count = get_db().execute(
            "SELECT COUNT(*) FROM users WHERE LENGTH(username) = 500"
        ).fetchone()[0]
        assert count == 0


# REGRESSION BUG #5: email addresses longer than 254 characters are rejected.
def test_very_long_booking_email_is_rejected(app, client):
    login(client)
    form = valid_booking()
    form["email"] = "a" * 250 + "@example.com"

    response = client.post("/book", data=form, follow_redirects=True)

    assert b"Email address must be 254 characters or fewer." in response.data
    with app.app_context():
        count = get_db().execute("SELECT COUNT(*) FROM appointments").fetchone()[0]
        assert count == 0

