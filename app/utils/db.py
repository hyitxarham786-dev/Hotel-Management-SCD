"""
Database utility module - handles MySQL connection and schema initialization.
Clean, single-responsibility module following SRP (Clean Code principles).
"""

import mysql.connector
from mysql.connector import Error


# ── Configuration ─────────────────────────────────────────────────────────────
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",          # <-- change to your MySQL password
    "database": "hotel_db",
    "autocommit": False,
}

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    username    VARCHAR(50)  UNIQUE NOT NULL,
    password    VARCHAR(255) NOT NULL,
    role        ENUM('admin','receptionist') DEFAULT 'receptionist',
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS rooms (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    room_number  VARCHAR(10) UNIQUE NOT NULL,
    room_type    ENUM('Single','Double','Suite') NOT NULL,
    price        DECIMAL(10,2) NOT NULL,
    status       ENUM('Available','Booked','Maintenance') DEFAULT 'Available',
    description  TEXT
);

CREATE TABLE IF NOT EXISTS customers (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    full_name    VARCHAR(100) NOT NULL,
    email        VARCHAR(100) UNIQUE NOT NULL,
    phone        VARCHAR(20)  NOT NULL,
    cnic         VARCHAR(20)  NOT NULL,
    address      TEXT,
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS bookings (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    customer_id   INT NOT NULL,
    room_id       INT NOT NULL,
    check_in      DATE NOT NULL,
    check_out     DATE NOT NULL,
    total_amount  DECIMAL(10,2),
    status        ENUM('Confirmed','CheckedIn','CheckedOut','Cancelled') DEFAULT 'Confirmed',
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(id),
    FOREIGN KEY (room_id)     REFERENCES rooms(id)
);

CREATE TABLE IF NOT EXISTS billing (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    booking_id   INT NOT NULL UNIQUE,
    extra_charges DECIMAL(10,2) DEFAULT 0.00,
    discount      DECIMAL(10,2) DEFAULT 0.00,
    total_paid    DECIMAL(10,2),
    payment_method ENUM('Cash','Card','Online') DEFAULT 'Cash',
    paid_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (booking_id) REFERENCES bookings(id)
);

CREATE TABLE IF NOT EXISTS feedback (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    booking_id  INT NOT NULL,
    rating      TINYINT CHECK (rating BETWEEN 1 AND 5),
    comments    TEXT,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(id),
    FOREIGN KEY (booking_id)  REFERENCES bookings(id)
);
"""

SEED_SQL = """
INSERT IGNORE INTO users (username, password, role)
VALUES ('admin', 'admin123', 'admin');

INSERT IGNORE INTO rooms (room_number, room_type, price, status, description) VALUES
('101', 'Single', 2500.00, 'Available', 'Cozy single room with garden view'),
('102', 'Single', 2500.00, 'Available', 'Cozy single room with garden view'),
('201', 'Double', 4500.00, 'Available', 'Spacious double room with balcony'),
('202', 'Double', 4500.00, 'Available', 'Spacious double room with balcony'),
('301', 'Suite',  9000.00, 'Available', 'Luxury suite with ocean view and jacuzzi');
"""


# ── Connection helpers ─────────────────────────────────────────────────────────

def get_connection():
    """Return a live MySQL connection. Raises on failure."""
    conn = mysql.connector.connect(**DB_CONFIG)
    return conn


def initialize_database():
    """Create database + tables + seed data if not already present."""
    # Connect without specifying the database first so we can CREATE it
    cfg = {k: v for k, v in DB_CONFIG.items() if k != "database"}
    conn = mysql.connector.connect(**cfg)
    cursor = conn.cursor()

    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
    cursor.execute(f"USE {DB_CONFIG['database']}")

    for statement in SCHEMA_SQL.strip().split(";"):
        stmt = statement.strip()
        if stmt:
            cursor.execute(stmt)

    for statement in SEED_SQL.strip().split(";"):
        stmt = statement.strip()
        if stmt:
            cursor.execute(stmt)

    conn.commit()
    cursor.close()
    conn.close()
