"""
SQLite Simulated Cloud Database Layer
Stores only filtered, validated data, alerts, and control events.
"""

import sqlite3
import os
from config import DATABASE_PATH

def init_db():
    """Initializes the SQLite database with sensor_data, alerts, and control_events tables."""
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    # 1. sensor_data table (Only stores filtered/summarized readings)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sensor_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            temperature REAL NOT NULL,
            humidity REAL NOT NULL,
            soil_moisture REAL NOT NULL,
            light_intensity REAL NOT NULL,
            storage_reason TEXT DEFAULT 'FILTERED_TELEMETRY'
        )
    ''')

    # 2. alerts table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            alert_type TEXT NOT NULL,
            parameter TEXT NOT NULL,
            value REAL NOT NULL,
            action TEXT NOT NULL
        )
    ''')

    # 3. control_events table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS control_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            ventilation TEXT NOT NULL,
            irrigation TEXT NOT NULL,
            grow_light TEXT NOT NULL,
            humidifier TEXT NOT NULL,
            trigger_reason TEXT
        )
    ''')

    conn.commit()
    conn.close()

def insert_filtered_sensor_data(timestamp, temp, humidity, soil, light, reason='FILTERED_TELEMETRY'):
    """Inserts a filtered microclimate reading into the cloud database."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO sensor_data (timestamp, temperature, humidity, soil_moisture, light_intensity, storage_reason)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (timestamp, temp, humidity, soil, light, reason))
    conn.commit()
    inserted_id = cursor.lastrowid
    conn.close()
    return inserted_id

def insert_alert(timestamp, alert_type, parameter, value, action):
    """Inserts an alert event into the alerts table."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO alerts (timestamp, alert_type, parameter, value, action)
        VALUES (?, ?, ?, ?, ?)
    ''', (timestamp, alert_type, parameter, value, action))
    conn.commit()
    conn.close()

def insert_control_event(timestamp, ventilation, irrigation, grow_light, humidifier, reason=""):
    """Inserts a control action event when actuators transition states."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO control_events (timestamp, ventilation, irrigation, grow_light, humidifier, trigger_reason)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (timestamp, ventilation, irrigation, grow_light, humidifier, reason))
    conn.commit()
    conn.close()

def get_recent_sensor_data(limit=25):
    """Fetches recent filtered sensor readings."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM sensor_data ORDER BY id DESC LIMIT ?', (limit,))
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows

def get_recent_alerts(limit=25):
    """Fetches recent microclimate alerts."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM alerts ORDER BY id DESC LIMIT ?', (limit,))
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows

def get_recent_control_events(limit=25):
    """Fetches recent actuator control events."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM control_events ORDER BY id DESC LIMIT ?', (limit,))
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows

def get_cloud_record_count():
    """Returns the total number of records stored in the cloud sensor_data table."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM sensor_data')
    count = cursor.fetchone()[0]
    conn.close()
    return count

def clear_all_tables():
    """Resets all simulation database tables."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM sensor_data')
    cursor.execute('DELETE FROM alerts')
    cursor.execute('DELETE FROM control_events')
    conn.commit()
    conn.close()
