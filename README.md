# Parking Slot Booking System

A web application built with **Python (Flask)** and **SQLite** that lets users register,
log in, view real-time parking slot availability, book a slot, cancel a booking, and view
their booking history.

## Tech Stack
- **Backend:** Python, Flask
- **Database:** SQLite (file-based, no separate server needed)
- **Frontend:** HTML, CSS, Jinja2 templates
- **Security:** Passwords hashed with Werkzeug's `generate_password_hash`

## Project Structure
```
parking_app/
├── app.py              # Main Flask application (routes/controllers)
├── database.py         # Database schema + seed data
├── requirements.txt    # Python dependencies
├── static/
│   └── style.css       # Styling
└── templates/
    ├── base.html        # Shared layout (navbar, alerts, footer)
    ├── home.html         # Landing page
    ├── register.html     # Registration form
    ├── login.html        # Login form
    ├── dashboard.html     # Slot grid + active bookings
    ├── book_slot.html    # Booking form for a chosen slot
    └── history.html      # Full booking history
```

## How to Run

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Run the app (this also creates and seeds the database automatically):
   ```
   python app.py
   ```

3. Open your browser at: **http://127.0.0.1:5000**

### Quick Demo Login
- Email: `demo@parking.com`
- Password: `demo123`

(Or register a new account from the Register page.)

## Features
1. **User Authentication** – Register/Login with hashed passwords and session management.
2. **Real-time Slot Dashboard** – 12 seeded parking slots across 3 locations (Ground Floor,
   First Floor, Basement), each tagged by vehicle type (Car/Bike/SUV) and live status
   (Available/Booked).
3. **Slot Booking** – Pick an available slot, enter vehicle number, date, and time window.
4. **Cancel Booking** – Cancel an active booking; the slot automatically becomes available again.
5. **Booking History** – See all past and current bookings with status (confirmed/cancelled).
6. **Stats Overview** – Dashboard shows total/available/booked slot counts at a glance.

## Database Schema
- **users** (id, name, email, password, phone, created_at)
- **slots** (id, slot_number, location, vehicle_type, status)
- **bookings** (id, user_id, slot_id, vehicle_number, booking_date, start_time, end_time, status, created_at)

## Possible Future Enhancements (good to mention if your lecturer asks about scope)
- Admin panel to add/remove slots
- Payment gateway integration
- Slot pricing based on duration
- Email/SMS confirmation
- QR-code based entry/exit

## How It Works (for your viva/demo)
1. A user registers → their record is stored in the `users` table with a hashed password.
2. On login, Flask creates a session storing `user_id`.
3. The dashboard queries the `slots` table and shows every slot's live status.
4. Booking a slot inserts a row into `bookings` and flips that slot's status to `booked`.
5. Cancelling flips the slot back to `available` and marks the booking as `cancelled`
   (kept in history, not deleted — so past activity is auditable).
