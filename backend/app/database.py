import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "jalmitra.db"

def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con = connect()
    con.executescript("""
    CREATE TABLE IF NOT EXISTS farmers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        farmer_name TEXT NOT NULL,
        village TEXT,
        district TEXT,
        state TEXT,
        language TEXT,
        latitude REAL,
        longitude REAL,
        land_area REAL,
        land_unit TEXT,
        soil_type TEXT,
        crop_name TEXT,
        sowing_date TEXT,
        harvest_date TEXT,
        irrigation_method TEXT,
        last_irrigation TEXT
    );
    CREATE TABLE IF NOT EXISTS activities (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        farmer_id INTEGER,
        stage_name TEXT,
        activity TEXT,
        activity_date TEXT,
        completed INTEGER DEFAULT 0
    );
    """)
    con.commit()
    con.close()
