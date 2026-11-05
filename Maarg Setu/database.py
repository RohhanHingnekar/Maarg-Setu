import sqlite3
import os
from werkzeug.security import generate_password_hash
from config import Config

def get_db_connection():
    """Create and return a database connection with dict-like row access."""
    conn = sqlite3.connect(Config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    """Initialize SQLite tables and indexes matching requirements."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. users
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user', -- 'user' or 'admin'
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 2. bus_stops
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bus_stops (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stop_name TEXT NOT NULL,
            area TEXT NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            facilities TEXT DEFAULT 'Shelter, Seating'
        )
    ''')

    # 3. bus_routes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bus_routes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            route_number TEXT NOT NULL UNIQUE,
            route_name TEXT NOT NULL,
            start_stop_id INTEGER NOT NULL,
            end_stop_id INTEGER NOT NULL,
            estimated_duration INTEGER NOT NULL, -- minutes
            operating_start TEXT NOT NULL DEFAULT '06:00',
            operating_end TEXT NOT NULL DEFAULT '22:00',
            color_code TEXT DEFAULT '#2563eb',
            FOREIGN KEY (start_stop_id) REFERENCES bus_stops (id) ON DELETE RESTRICT,
            FOREIGN KEY (end_stop_id) REFERENCES bus_stops (id) ON DELETE RESTRICT
        )
    ''')

    # 4. route_stops
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS route_stops (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            route_id INTEGER NOT NULL,
            stop_id INTEGER NOT NULL,
            stop_order INTEGER NOT NULL,
            distance_from_previous REAL DEFAULT 0.0, -- in kilometers
            FOREIGN KEY (route_id) REFERENCES bus_routes (id) ON DELETE CASCADE,
            FOREIGN KEY (stop_id) REFERENCES bus_stops (id) ON DELETE RESTRICT
        )
    ''')

    # 5. schedules
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            route_id INTEGER NOT NULL,
            departure_time TEXT NOT NULL,
            operating_days TEXT NOT NULL DEFAULT 'Mon-Sun',
            FOREIGN KEY (route_id) REFERENCES bus_routes (id) ON DELETE CASCADE
        )
    ''')

    # 6. fares
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS fares (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            route_id INTEGER NOT NULL,
            fare_amount REAL NOT NULL,
            FOREIGN KEY (route_id) REFERENCES bus_routes (id) ON DELETE CASCADE
        )
    ''')

    # 7. favourites
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS favourites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            route_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, route_id),
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
            FOREIGN KEY (route_id) REFERENCES bus_routes (id) ON DELETE CASCADE
        )
    ''')

    # 8. search_history
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS search_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            source TEXT NOT NULL,
            destination TEXT NOT NULL,
            searched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE SET NULL
        )
    ''')

    # 9. announcements
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS announcements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            route_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (route_id) REFERENCES bus_routes (id) ON DELETE SET NULL
        )
    ''')

    # Create Indexes for fast lookup
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_route_stops_route ON route_stops(route_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_route_stops_stop ON route_stops(stop_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_search_history_user ON search_history(user_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_favourites_user ON favourites(user_id)')

    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    print("Database initialized successfully.")
