import sqlite3
import os

DB_FILE = "assist_system.db"

def get_db_connection():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Create caretakers table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS caretakers (
            caretaker_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            phone TEXT
        )
    """)

    # Create patients table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
            caretaker_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            age INTEGER,
            condition TEXT,
            face_dataset_path TEXT,
            FOREIGN KEY(caretaker_id) REFERENCES caretakers(caretaker_id)
        )
    """)

    # Create shortcuts table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS shortcuts (
            shortcut_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            phrase_text TEXT NOT NULL,
            icon_name TEXT,
            grid_position TEXT,
            FOREIGN KEY(patient_id) REFERENCES patients(patient_id)
        )
    """)

    # Create message_history table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS message_history (
            message_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            message_text TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(patient_id) REFERENCES patients(patient_id)
        )
    """)

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database initialized.")
