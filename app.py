from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from database import get_connection, init_db

app = Flask(__name__)
app.secret_key = "parking_slot_booking_secret_key_2026"


# ---------- Helper ----------
def login_required(func):
    from functools import wraps

    @wraps(func)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login to continue.", "warning")
            return redirect(url_for("login"))
        return func(*args, **kwargs)

    return wrapper


# ---------- Routes ----------
@app.route("/")
def home():
    return render_template("home.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        phone = request.form["phone"].strip()
        password = request.form["password"]

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id FROM users WHERE email = ?", (email,))
        if cur.fetchone():
            flash("An account with this email already exists.", "danger")
            conn.close()
            return redirect(url_for("register"))

        cur.execute(
            "INSERT INTO users (name, email, password, phone, created_at) VALUES (?, ?, ?, ?, ?)",
            (name, email, generate_password_hash(password), phone,
             datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
        conn.commit()
        conn.close()
        flash("Registration successful! Please login.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email = ?", (email,))
        user = cur.fetchone()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            flash(f"Welcome back, {user['name']}!", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid email or password.", "danger")
            return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("home"))


@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM slots ORDER BY slot_number")
    slots = cur.fetchall()

    cur.execute("""
        SELECT bookings.*, slots.slot_number, slots.location, slots.vehicle_type
        FROM bookings
        JOIN slots ON bookings.slot_id = slots.id
        WHERE bookings.user_id = ? AND bookings.status = 'confirmed'
        ORDER BY bookings.booking_date, bookings.start_time
    """, (session["user_id"],))
    my_bookings = cur.fetchall()

    total = len(slots)
    available = len([s for s in slots if s["status"] == "available"])

    conn.close()
    return render_template(
        "dashboard.html",
        slots=slots,
        my_bookings=my_bookings,
        total=total,
        available=available,
        booked=total - available,
    )


@app.route("/book/<int:slot_id>", methods=["GET", "POST"])
@login_required
def book_slot(slot_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM slots WHERE id = ?", (slot_id,))
    slot = cur.fetchone()

    if not slot:
        flash("Slot not found.", "danger")
        conn.close()
        return redirect(url_for("dashboard"))

    if slot["status"] != "available":
        flash("Sorry, this slot is already booked.", "danger")
        conn.close()
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        vehicle_number = request.form["vehicle_number"].strip().upper()
        booking_date = request.form["booking_date"]
        start_time = request.form["start_time"]
        end_time = request.form["end_time"]

        cur.execute(
            """INSERT INTO bookings
               (user_id, slot_id, vehicle_number, booking_date, start_time, end_time, status, created_at)
               VALUES (?, ?, ?, ?, ?, ?, 'confirmed', ?)""",
            (session["user_id"], slot_id, vehicle_number, booking_date, start_time, end_time,
             datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
        cur.execute("UPDATE slots SET status = 'booked' WHERE id = ?", (slot_id,))
        conn.commit()
        conn.close()
        flash(f"Slot {slot['slot_number']} booked successfully!", "success")
        return redirect(url_for("dashboard"))

    conn.close()
    return render_template("book_slot.html", slot=slot)


@app.route("/cancel/<int:booking_id>")
@login_required
def cancel_booking(booking_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM bookings WHERE id = ? AND user_id = ?", (booking_id, session["user_id"]))
    booking = cur.fetchone()

    if not booking:
        flash("Booking not found.", "danger")
        conn.close()
        return redirect(url_for("dashboard"))

    cur.execute("UPDATE bookings SET status = 'cancelled' WHERE id = ?", (booking_id,))
    cur.execute("UPDATE slots SET status = 'available' WHERE id = ?", (booking["slot_id"],))
    conn.commit()
    conn.close()
    flash("Booking cancelled successfully.", "info")
    return redirect(url_for("dashboard"))


@app.route("/history")
@login_required
def history():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT bookings.*, slots.slot_number, slots.location, slots.vehicle_type
        FROM bookings
        JOIN slots ON bookings.slot_id = slots.id
        WHERE bookings.user_id = ?
        ORDER BY bookings.created_at DESC
    """, (session["user_id"],))
    all_bookings = cur.fetchall()
    conn.close()
    return render_template("history.html", bookings=all_bookings)


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)
