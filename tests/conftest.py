import pytest
from werkzeug.security import generate_password_hash

from app import app as flask_app
from app import get_db, init_db


@pytest.fixture
def app(tmp_path):
    """Create a fresh database for every test."""
    flask_app.config.update(
        TESTING=True,
        DATABASE=str(tmp_path / "test.sqlite"),
        SECRET_KEY="test-secret",
    )

    with flask_app.app_context():
        init_db()
        db = get_db()
        db.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            ("client", generate_password_hash("clientpass"), "client"),
        )
        db.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            ("staff", generate_password_hash("staffpass"), "staff"),
        )
        db.commit()

    yield flask_app


@pytest.fixture
def client(app):
    return app.test_client()


def login(client, username="client", password="clientpass"):
    """Log in a test user."""
    return client.post(
        "/login",
        data={"username": username, "password": password},
    )

