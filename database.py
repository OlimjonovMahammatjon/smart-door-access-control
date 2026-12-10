import sqlite3
from datetime import datetime

DB_NAME = "security_system.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Hodimlar jadvali
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            position TEXT NOT NULL,
            image_path TEXT NOT NULL,
            is_active INTEGER DEFAULT 1,
            created_at TEXT
        )
    ''')

    # Eshik harakatlari jurnali (Logs)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS access_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            person_name TEXT NOT NULL,
            status TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    ''')

    conn.commit()
    conn.close()


def add_employee(full_name, position, image_path):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        "INSERT INTO employees (full_name, position, image_path, created_at) VALUES (?, ?, ?, ?)",
        (full_name, position, image_path, now)
    )
    conn.commit()
    conn.close()


def get_active_employees():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, full_name, position, image_path FROM employees WHERE is_active = 1")
    rows = cursor.fetchall()
    conn.close()
    return rows


def remove_employee(emp_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE employees SET is_active = 0 WHERE id = ?", (emp_id,))
    conn.commit()
    conn.close()


def log_access(person_name, status):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        "INSERT INTO access_logs (person_name, status, timestamp) VALUES (?, ?, ?)",
        (person_name, status, now)
    )
    conn.commit()
    conn.close()


def get_recent_logs(limit=10):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT person_name, status, timestamp FROM access_logs ORDER BY id DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()
    return rows