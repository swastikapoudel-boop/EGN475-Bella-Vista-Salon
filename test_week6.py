import os
import tempfile

from app import app


database_file = tempfile.NamedTemporaryFile(delete=False)
database_file.close()

app.config["TESTING"] = True
app.config["DATABASE"] = database_file.name

runner = app.test_cli_runner()
result = runner.invoke(args=["init-db"])
assert result.exit_code == 0

client = app.test_client()

# The seeded staff password is stored as a hash, not readable text.
with app.app_context():
    from app import get_db

    staff = get_db().execute(
        "SELECT password_hash FROM users WHERE username = ?",
        ("staff",),
    ).fetchone()
    assert staff["password_hash"].startswith("scrypt:")

# Guests must log in before opening protected pages.
response = client.get("/appointments")
assert response.status_code == 302
assert "/login" in response.headers["Location"]

# A new account becomes a client account.
response = client.post(
    "/register",
    data={"username": "swastika", "password": "password123"},
    follow_redirects=True,
)
assert b"Account created" in response.data

# Duplicate usernames show a friendly message.
response = client.post(
    "/register",
    data={"username": "swastika", "password": "password123"},
    follow_redirects=True,
)
assert b"That username is taken" in response.data

# Wrong passwords do not create a session.
response = client.post(
    "/login",
    data={"username": "swastika", "password": "wrongpass"},
    follow_redirects=True,
)
assert b"Incorrect username or password" in response.data

# A client can log in but cannot open staff pages.
client.post("/login", data={"username": "swastika", "password": "password123"})
response = client.get("/staff/services")
assert response.status_code == 403

# The first client can create and see an appointment.
response = client.post(
    "/book",
    data={
        "client_name": "Swastika",
        "email": "swastika@example.com",
        "service_id": "1",
        "appointment_date": "2027-01-15",
        "appointment_time": "10:00",
    },
    follow_redirects=True,
)
assert b"Women&#39;s Haircut" in response.data

# A second client cannot see the first client's appointment.
client.get("/logout")
client.post(
    "/register",
    data={"username": "secondclient", "password": "password456"},
)
client.post(
    "/login",
    data={"username": "secondclient", "password": "password456"},
)
response = client.get("/appointments")
assert b"Women&#39;s Haircut" not in response.data

# A missing page uses the custom 404 template.
response = client.get("/does-not-exist")
assert response.status_code == 404
assert b"Page Not Found" in response.data

# The seeded staff account can open staff pages.
client.get("/logout")
client.post("/login", data={"username": "staff", "password": "salonstaff"})
response = client.get("/staff/services")
assert response.status_code == 200
assert b"Manage Services" in response.data

os.unlink(database_file.name)
print("All Week 6 access checks passed.")
