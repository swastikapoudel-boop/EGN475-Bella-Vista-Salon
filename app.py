import os
import sqlite3
import functools
from datetime import date, time

from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import generate_password_hash
from werkzeug.security import check_password_hash

ALLOWED_STATUS_CHANGES = {
    "requested": ["confirmed", "canceled"],
    "confirmed": ["completed", "canceled"],
    "completed": [],
    "canceled": [],
}
app = Flask(__name__, instance_relative_config=True)

app.config.from_mapping(
    DATABASE=os.path.join(app.instance_path, "salon.sqlite"),
    SECRET_KEY=os.environ.get("SECRET_KEY", "dev"),
)

os.makedirs(app.instance_path, exist_ok=True)


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row

    return g.db


def close_db(error=None):
    db = g.pop("db", None)

    if db is not None:
        db.close()


def init_db():
    db = get_db()

    with app.open_resource("schema.sql") as schema_file:
        db.executescript(schema_file.read().decode("utf-8"))


@app.cli.command("init-db")
def init_db_command():
    init_db()
    db = get_db()
    db.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        ("staff", generate_password_hash("salonstaff"), "staff"),
    )
    db.commit()
    print("Initialized the salon database.")
    print("Staff login: staff / salonstaff")


app.teardown_appcontext(close_db)


@app.errorhandler(403)
def forbidden(error):
    return render_template("403.html"), 403


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


@app.before_request
def load_logged_in_user():
    user_id = session.get("user_id")

    if user_id is None:
        g.user = None
    else:
        g.user = get_db().execute(
            "SELECT * FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        error = None

        if not username:
            error = "Username is required."
        elif len(username) > 50:
            error = "Username must be 50 characters or fewer."
        elif len(password) < 8:
            error = "Password must be at least 8 characters."

        if error is None:
            try:
                db = get_db()
                db.execute(
                    "INSERT INTO users (username, password_hash, role) VALUES (?, ?, 'client')",
                    (username, generate_password_hash(password)),
                )
                db.commit()
            except sqlite3.IntegrityError:
                error = "That username is taken."
            else:
                flash("Account created. Please log in.")
                return redirect(url_for("login"))

        flash(error)

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = get_db().execute(
            "SELECT * FROM users WHERE username = ?",
            (username,),
        ).fetchone()

        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Incorrect username or password.")
        else:
            session.clear()
            session["user_id"] = user["id"]
            flash("You are now logged in.")
            return redirect(url_for("home"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You are now logged out.")
    return redirect(url_for("home"))


def login_required(view):
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            flash("Please log in to continue.")
            return redirect(url_for("login"))

        return view(**kwargs)

    return wrapped_view


def staff_required(view):
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.user["role"] != "staff":
            abort(403)

        return view(**kwargs)

    return wrapped_view


def valid_email(email):
    """Check the basic shape of an email address."""
    if email.count("@") != 1 or " " in email:
        return False

    local_part, domain = email.split("@")
    return bool(local_part and domain and "." in domain)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/services")
def services():
    service_rows = get_db().execute(
        """
        SELECT id, name, description, duration, price
        FROM services
        WHERE active = 1
        ORDER BY name
        """
    ).fetchall()

    return render_template("services.html", services=service_rows)


@app.route("/book", methods=("GET", "POST"))
@login_required
def book_appointment():
    db = get_db()
    service_rows = db.execute(
        """
        SELECT id, name, duration, price
        FROM services
        WHERE active = 1
        ORDER BY name
        """
    ).fetchall()

    if request.method == "POST":
        client_name = request.form.get("client_name", "").strip()
        email = request.form.get("email", "").strip()
        service_id = request.form.get("service_id", type=int)
        appointment_date = request.form.get("appointment_date", "").strip()
        appointment_time = request.form.get("appointment_time", "").strip()

        error = None
        valid_service = None

        if service_id is not None:
            valid_service = db.execute(
                "SELECT id FROM services WHERE id = ? AND active = 1",
                (service_id,),
            ).fetchone()

        if not client_name:
            error = "Your name is required."
        elif len(client_name) > 100:
            error = "Your name must be 100 characters or fewer."
        elif not valid_email(email):
            error = "Enter a valid email address."
        elif len(email) > 254:
            error = "Email address must be 254 characters or fewer."
        elif valid_service is None:
            error = "Choose an available service."
        elif not appointment_date:
            error = "Choose an appointment date."
        elif not appointment_time:
            error = "Choose an appointment time."

        if error is None:
            try:
                selected_date = date.fromisoformat(appointment_date)
            except ValueError:
                error = "Enter a valid appointment date."

        if error is None and selected_date < date.today():
            error = "Appointment date cannot be in the past."

        if error is None:
            try:
                selected_time = time.fromisoformat(appointment_time)
            except ValueError:
                error = "Enter a valid appointment time."

        if error is None:
            opening_time = time(9, 0)
            closing_time = time(17, 30)

            if selected_time < opening_time or selected_time > closing_time:
                error = "Appointment time must be between 9:00 AM and 5:30 PM."

        if error is None:
            existing_appointment = db.execute(
                """
                SELECT id FROM appointments
                WHERE appointment_date = ?
                  AND appointment_time = ?
                  AND status != 'canceled'
                """,
                (appointment_date, appointment_time),
            ).fetchone()

            if existing_appointment is not None:
                error = "That appointment time is already taken."

        if error is None:
            db.execute(
                """
                INSERT INTO appointments (
                    client_name,
                    email,
                    service_id,
                    appointment_date,
                    appointment_time,
                    status,
                    user_id
                )
                VALUES (?, ?, ?, ?, ?, 'requested', ?)
                """,
                (
                    client_name,
                    email,
                    service_id,
                    appointment_date,
                    appointment_time,
                    g.user["id"],
                ),
            )
            db.commit()
            flash("Your appointment request was saved.")
            return redirect(url_for("appointments"))

        flash(error)

    selected_service_id = request.args.get("service_id", type=int)
    return render_template(
        "booking.html",
        services=service_rows,
        selected_service_id=selected_service_id,
    )

def validate_service(form):
    errors = []

    name = form.get("name", "").strip()
    description = form.get("description", "").strip()
    duration = form.get("duration", type=int)
    price = form.get("price", type=float)

    if not name:
        errors.append("Service name is required.")

    if duration is None or duration < 15 or duration > 240:
        errors.append("Duration must be between 15 and 240 minutes.")

    if price is None or price <= 0:
        errors.append("Price must be greater than $0.")

    # Our additional validation rule
    if len(description) < 10:
        errors.append("Description must contain at least 10 characters.")

    service = {
        "name": name,
        "description": description,
        "duration": duration,
        "price": price,
    }

    return errors, service

@app.route("/appointments")
@login_required
def appointments():
    db = get_db()

    appointment_query = """
        SELECT
            appointments.id,
            appointments.client_name,
            appointments.email,
            appointments.appointment_date,
            appointments.appointment_time,
            appointments.status,
            services.name AS service_name
        FROM appointments
        JOIN services ON services.id = appointments.service_id
    """

    if g.user["role"] == "staff":
        appointment_rows = db.execute(
            appointment_query + " ORDER BY appointments.appointment_date, appointments.appointment_time"
        ).fetchall()
    else:
        appointment_rows = db.execute(
            appointment_query
            + " WHERE appointments.user_id = ? ORDER BY appointments.appointment_date, appointments.appointment_time",
            (g.user["id"],),
        ).fetchall()

    status_counts = {
        "requested": 0,
        "confirmed": 0,
        "completed": 0,
        "canceled": 0,
    }
    for appointment in appointment_rows:
        status_counts[appointment["status"]] += 1

    return render_template(
        "appointments.html",
        appointments=appointment_rows,
        status_counts=status_counts,
    )


@app.route("/staff/services", methods=["GET", "POST"])
@login_required
@staff_required
def manage_services():
    db = get_db()

    if request.method == "POST":
        errors, service = validate_service(request.form)

        if not errors:
            db.execute(
                """
                INSERT INTO services (name, description, duration, price, active)
                VALUES (?, ?, ?, ?, 1)
                """,
                (
                    service["name"],
                    service["description"],
                    service["duration"],
                    service["price"],
                ),
            )
            db.commit()
            flash("Service added successfully.")
            return redirect(url_for("manage_services"))

        services = db.execute(
            "SELECT * FROM services ORDER BY name"
        ).fetchall()

        return render_template(
            "services_admin.html",
            services=services,
            errors=errors,
            form_data=service,
        )

    services = db.execute(
        "SELECT * FROM services ORDER BY name"
    ).fetchall()

    return render_template(
        "services_admin.html",
        services=services,
        errors=[],
        form_data={},
    )

@app.route("/staff/services/<int:service_id>/edit", methods=["GET", "POST"])
@login_required
@staff_required
def edit_service(service_id):
    db = get_db()

    service = db.execute(
        "SELECT * FROM services WHERE id = ?",
        (service_id,),
    ).fetchone()

    if service is None:
        abort(404)

    if request.method == "POST":
        errors, form_data = validate_service(request.form)

        if not errors:
            db.execute(
                """
                UPDATE services
                SET name = ?, description = ?, duration = ?, price = ?
                WHERE id = ?
                """,
                (
                    form_data["name"],
                    form_data["description"],
                    form_data["duration"],
                    form_data["price"],
                    service_id,
                ),
            )
            db.commit()
            flash("Service updated successfully.")
            return redirect(url_for("manage_services"))

        return render_template(
            "service_form.html",
            service=form_data,
            errors=errors,
        )

    return render_template(
        "service_form.html",
        service=service,
        errors=[],
    )
    
@app.route("/staff/services/<int:service_id>/delete", methods=["POST"])
@login_required
@staff_required
def delete_service(service_id):
    db = get_db()

    service = db.execute(
        "SELECT * FROM services WHERE id = ?",
        (service_id,),
    ).fetchone()

    if service is None:
        abort(404)

    appointment_count = db.execute(
        "SELECT COUNT(*) FROM appointments WHERE service_id = ?",
        (service_id,),
    ).fetchone()[0]

    if appointment_count > 0:
        db.execute(
            "UPDATE services SET active = 0 WHERE id = ?",
            (service_id,),
        )
        flash("Service has appointments, so it was marked unavailable.")
    else:
        db.execute(
            "DELETE FROM services WHERE id = ?",
            (service_id,),
        )
        flash("Service deleted successfully.")

    db.commit()
    return redirect(url_for("manage_services"))

@app.route("/appointments/<int:appointment_id>/status", methods=["POST"])
@login_required
@staff_required
def change_appointment_status(appointment_id):
    db = get_db()

    appointment = db.execute(
        "SELECT * FROM appointments WHERE id = ?",
        (appointment_id,),
    ).fetchone()

    if appointment is None:
        abort(404)

    current_status = appointment["status"]
    new_status = request.form.get("status", "").strip()

    allowed_statuses = ALLOWED_STATUS_CHANGES.get(current_status, [])

    if new_status not in allowed_statuses:
        flash("That status change is not allowed.")
        return redirect(url_for("appointments"))

    result = db.execute(
        """
        UPDATE appointments
        SET status = ?
        WHERE id = ? AND status = ?
        """,
        (new_status, appointment_id, current_status),
    )

    if result.rowcount != 1:
        db.rollback()
        flash("The appointment changed in another tab. Please try again.")
        return redirect(url_for("appointments"))

    db.commit()
    flash(f"Appointment status changed to {new_status}.")
    return redirect(url_for("appointments"))


@app.route("/appointments/<int:appointment_id>/cancel", methods=["POST"])
@login_required
def cancel_appointment(appointment_id):
    db = get_db()

    appointment = db.execute(
        "SELECT * FROM appointments WHERE id = ? AND user_id = ?",
        (appointment_id, g.user["id"]),
    ).fetchone()

    if appointment is None:
        abort(404)

    if appointment["status"] not in ["requested", "confirmed"]:
        flash("This appointment can no longer be canceled.")
        return redirect(url_for("appointments"))

    db.execute(
        "UPDATE appointments SET status = 'canceled' WHERE id = ? AND user_id = ?",
        (appointment_id, g.user["id"]),
    )
    db.commit()
    flash("Your appointment was canceled.")
    return redirect(url_for("appointments"))
