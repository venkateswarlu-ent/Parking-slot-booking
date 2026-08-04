import sqlite3
from datetime import datetime

DB_NAME = "parking.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            phone TEXT,
            created_at TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS slots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            slot_number TEXT UNIQUE NOT NULL,
            location TEXT NOT NULL,
            vehicle_type TEXT NOT NULL,
            status TEXT DEFAULT 'available'
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            slot_id INTEGER NOT NULL,
            vehicle_number TEXT NOT NULL,
            booking_date TEXT NOT NULL,
            start_time TEXT NOT NULL,
            end_time TEXT NOT NULL,
            status TEXT DEFAULT 'confirmed',
            created_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (slot_id) REFERENCES slots (id)
        )
    """)

    # Seed some parking slots if table is empty
    cur.execute("SELECT COUNT(*) FROM slots")
    count = cur.fetchone()[0]
    if count == 0:
        sample_slots = [
            ("A1", "Ground Floor - Block A", "Car"),
            ("A2", "Ground Floor - Block A", "Car"),
            ("A3", "Ground Floor - Block A", "Bike"),
            ("A4", "Ground Floor - Block A", "Bike"),
            ("B1", "First Floor - Block B", "Car"),
            ("B2", "First Floor - Block B", "Car"),
            ("B3", "First Floor - Block B", "Bike"),
            ("B4", "First Floor - Block B", "Bike"),
            ("C1", "Basement - Block C", "Car"),
            ("C2", "Basement - Block C", "Car"),
            ("C3", "Basement - Block C", "SUV"),
            ("C4", "Basement - Block C", "SUV"),
        ]
        cur.executemany(
            "INSERT INTO slots (slot_number, location, vehicle_type) VALUES (?, ?, ?)",
            sample_slots,
        )

    # Seed a demo user (email: demo@parking.com / password: demo123) for quick testing
    cur.execute("SELECT COUNT(*) FROM users")
    ucount = cur.fetchone()[0]
    if ucount == 0:
        from werkzeug.security import generate_password_hash
        cur.execute(
            "INSERT INTO users (name, email, password, phone, created_at) VALUES (?, ?, ?, ?, ?)",
            ("Demo User", "demo@parking.com", generate_password_hash("demo123"),
             "9999999999", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print("Database initialized successfully with sample parking slots.")
