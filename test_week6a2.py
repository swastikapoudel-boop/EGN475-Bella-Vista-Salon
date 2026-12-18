import os
import tempfile

from werkzeug.security import generate_password_hash

from app import app, get_db, init_db


database_file = tempfile.NamedTemporaryFile(delete=False)
database_file.close()

app.config.update(
    TESTING=True,
    DATABASE=database_file.name,
    SECRET_KEY="test-secret",
)

try:
    with app.app_context():
        init_db()
        db = get_db()
        db.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            ("client", generate_password_hash("password123"), "client"),
        )
        client_id = db.execute(
            "SELECT id FROM users WHERE username = ?", ("client",)
        ).fetchone()[0]
        db.execute(
            """
            INSERT INTO appointments (
                client_name, email, service_id, appointment_date,
                appointment_time, status, user_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            ("Test Client", "client@example.com", 1, "2027-01-08", "10:00", "requested", client_id),
        )
        appointment_id = db.execute(
            "SELECT id FROM appointments WHERE user_id = ?", (client_id,)
        ).fetchone()[0]
        db.commit()

    client = app.test_client()
    client.post(
        "/login",
        data={"username": "client", "password": "password123"},
    )

    page = client.get("/appointments")
    assert b"Cancel appointment" in page.data

    response = client.post(
        f"/appointments/{appointment_id}/cancel",
        follow_redirects=True,
    )
    assert b"Your appointment was canceled." in response.data

    with app.app_context():
        status = get_db().execute(
            "SELECT status FROM appointments WHERE id = ?", (appointment_id,)
        ).fetchone()[0]
        assert status == "canceled"

    print("Finding 1 client cancellation test passed.")
finally:
    os.unlink(database_file.name)
