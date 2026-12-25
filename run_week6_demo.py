import os

from werkzeug.security import generate_password_hash

from app import app, get_db, init_db


demo_database = os.path.join(app.instance_path, "week6_demo.sqlite")
app.config["DATABASE"] = demo_database

with app.app_context():
    init_db()
    db = get_db()
    db.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        ("staff", generate_password_hash("salonstaff"), "staff"),
    )
    db.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        ("clientdemo", generate_password_hash("clientpass"), "client"),
    )
    db.commit()

app.run(port=5055)
