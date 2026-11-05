import sqlite3
from werkzeug.security import generate_password_hash
from database import get_db_connection, init_db

def seed_database():
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if already seeded
    cursor.execute("SELECT COUNT(*) as count FROM bus_stops")
    if cursor.fetchone()['count'] > 0:
        print("Database already contains data. Skipping re-seed.")
        conn.close()
        return

    print("Seeding database with realistic Ludhiana city transit data...")

    # 1. Seed Users
    users = [
        ('System Administrator', 'admin@maargsetu.in', generate_password_hash('adminpassword123'), 'admin'),
        ('Aarav Sharma', 'commuter@maargsetu.in', generate_password_hash('userpassword123'), 'user'),
        ('Harpreet Kaur', 'student@maargsetu.in', generate_password_hash('student123'), 'user')
    ]
    cursor.executemany(
        "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
        users
    )

    # 2. Seed Bus Stops (20 realistic Ludhiana locations)
    # Realistic coordinates in Ludhiana
    stops_data = [
        # (id, name, area, lat, lon, facilities)
        (1, "Ludhiana Junction Railway Station", "Old GT Road", 30.9125, 75.8540, "Shelter, Seating, Digital Display, Wheelchair Ramp, Lighting, Water Dispenser"),
        (2, "Clock Tower (Ghanta Ghar)", "Chaura Bazar", 30.9100, 75.8480, "Shelter, Seating, Lighting, Kiosk"),
        (3, "Amar Shaheed Sukhdev ISBT (Bus Stand)", "Link Road", 30.8930, 75.8450, "Shelter, Seating, Digital Display, Wheelchair Ramp, Restroom, Lighting, Ticket Counter"),
        (4, "Gill Chowk", "Gill Road", 30.8870, 75.8570, "Shelter, Seating, Lighting, CCTV"),
        (5, "Aarti Chowk", "Ferozepur Road", 30.9015, 75.8235, "Shelter, Seating, Digital Display, Wheelchair Ramp, Lighting"),
        (6, "Punjab Agricultural University (PAU Gate 2)", "Ferozepur Road", 30.9020, 75.8070, "Shelter, Seating, Wheelchair Ramp, Lighting, Cycle Stand"),
        (7, "Westend Mall / Wave Cinema", "Ferozepur Road", 30.8990, 75.7890, "Shelter, Seating, Lighting, Retail Access"),
        (8, "Bhaiwala Chowk", "Ferozepur Road", 30.9025, 75.8340, "Shelter, Seating, Lighting"),
        (9, "Model Town Gol Market", "Model Town", 30.8850, 75.8300, "Shelter, Seating, Lighting, Wheelchair Ramp"),
        (10, "Sarabha Nagar Market (Kipps)", "Sarabha Nagar", 30.8935, 75.8115, "Shelter, Seating, Lighting, Commercial Hub"),
        (11, "BRS Nagar Main Market", "BRS Nagar", 30.8860, 75.7980, "Shelter, Seating, Lighting"),
        (12, "Ghumar Mandi Market", "Civil Lines", 30.9080, 75.8320, "Shelter, Seating, Lighting, Shopping Zone"),
        (13, "Dholewal Chowk", "GT Road", 30.8960, 75.8710, "Shelter, Seating, Digital Display, Lighting"),
        (14, "Samrala Chowk", "Chandigarh Road", 30.9150, 75.8850, "Shelter, Seating, Digital Display, Lighting, Intercity Stop"),
        (15, "Jalandhar Bypass Chowk", "NH 44 GT Road North", 30.9410, 75.8320, "Shelter, Seating, Digital Display, Wheelchair Ramp, Lighting"),
        (16, "Sherpur Chowk", "Focal Point GT Road", 30.8920, 75.8980, "Shelter, Seating, Lighting, Heavy Transit Zone"),
        (17, "Dugri Phase 1 Main Road", "Dugri Urban Estate", 30.8680, 75.8370, "Shelter, Seating, Lighting"),
        (18, "Christian Medical College (CMC Hospital)", "Brown Road", 30.9180, 75.8610, "Shelter, Seating, Wheelchair Ramp, Hospital Direct, Lighting"),
        (19, "Jamalpur Chowk", "Chandigarh Road", 30.9130, 75.9120, "Shelter, Seating, Lighting"),
        (20, "Focal Point Phase 5", "Industrial Area", 30.8820, 75.9250, "Shelter, Seating, Lighting, Workers Hub")
    ]

    cursor.executemany(
        "INSERT INTO bus_stops (id, stop_name, area, latitude, longitude, facilities) VALUES (?, ?, ?, ?, ?, ?)",
        stops_data
    )

    # 3. Seed Bus Routes (7 interconnected routes)
    # (id, route_number, route_name, start_stop_id, end_stop_id, estimated_duration, operating_start, operating_end, color_code)
    routes_data = [
        (1, "101", "Green Express (NH44 - West Corridor)", 15, 7, 45, "06:00", "22:30", "#10b981"),
        (2, "102", "Metro Link (ISBT - Residential West)", 3, 11, 35, "06:15", "22:00", "#2563eb"),
        (3, "103", "City Circular Outer (East - South Loop)", 14, 10, 40, "06:30", "21:45", "#f59e0b"),
        (4, "104", "Industrial East Corridor (Bypass - Focal Point)", 15, 20, 50, "05:45", "23:00", "#8b5cf6"),
        (5, "105", "Heritage & Market Shuttle (Old City - Dugri)", 1, 17, 38, "07:00", "21:30", "#ec4899"),
        (6, "106", "South Industrial Connector (Dugri - Sherpur)", 17, 16, 32, "06:00", "22:00", "#06b6d4"),
        (7, "107", "Student & Education Shuttle (Station - PAU)", 1, 6, 25, "07:15", "20:30", "#3b82f6")
    ]

    cursor.executemany(
        "INSERT INTO bus_routes (id, route_number, route_name, start_stop_id, end_stop_id, estimated_duration, operating_start, operating_end, color_code) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        routes_data
    )

    # 4. Seed Route Stops (Sequences)
    # (route_id, stop_id, stop_order, distance_from_previous)
    route_stops_data = [
        # Route 101: 15 (Jalandhar Bypass) -> 2 (Clock Tower) -> 1 (Railway Station) -> 8 (Bhaiwala) -> 5 (Aarti Chowk) -> 6 (PAU) -> 7 (Westend Mall)
        (1, 15, 1, 0.0),
        (1, 2,  2, 3.8),
        (1, 1,  3, 1.1),
        (1, 8,  4, 2.4),
        (1, 5,  5, 1.2),
        (1, 6,  6, 1.8),
        (1, 7,  7, 2.1),

        # Route 102: 3 (ISBT) -> 8 (Bhaiwala Chowk) -> 5 (Aarti Chowk) -> 10 (Sarabha Nagar) -> 11 (BRS Nagar)
        (2, 3,  1, 0.0),
        (2, 8,  2, 1.9),
        (2, 5,  3, 1.2),
        (2, 10, 4, 1.7),
        (2, 11, 5, 2.0),

        # Route 103: 14 (Samrala Chowk) -> 13 (Dholewal) -> 4 (Gill Chowk) -> 3 (ISBT) -> 9 (Model Town) -> 10 (Sarabha Nagar)
        (3, 14, 1, 0.0),
        (3, 13, 2, 2.8),
        (3, 4,  3, 1.8),
        (3, 3,  4, 1.6),
        (3, 9,  5, 2.1),
        (3, 10, 6, 2.3),

        # Route 104: 15 (Jalandhar Bypass) -> 18 (CMC Hospital) -> 14 (Samrala Chowk) -> 19 (Jamalpur) -> 16 (Sherpur) -> 20 (Focal Point)
        (4, 15, 1, 0.0),
        (4, 18, 2, 3.2),
        (4, 14, 3, 2.4),
        (4, 19, 4, 2.7),
        (4, 16, 5, 2.6),
        (4, 20, 6, 3.1),

        # Route 105: 1 (Railway Station) -> 2 (Clock Tower) -> 12 (Ghumar Mandi) -> 5 (Aarti Chowk) -> 9 (Model Town) -> 17 (Dugri Phase 1)
        (5, 1,  1, 0.0),
        (5, 2,  2, 1.1),
        (5, 12, 3, 1.6),
        (5, 5,  4, 1.4),
        (5, 9,  5, 2.2),
        (5, 17, 6, 2.5),

        # Route 106: 17 (Dugri Phase 1) -> 9 (Model Town) -> 3 (ISBT) -> 4 (Gill Chowk) -> 13 (Dholewal) -> 16 (Sherpur Chowk)
        (6, 17, 1, 0.0),
        (6, 9,  2, 2.5),
        (6, 3,  3, 2.1),
        (6, 4,  4, 1.6),
        (6, 13, 5, 1.8),
        (6, 16, 6, 3.0),

        # Route 107: 1 (Railway Station) -> 12 (Ghumar Mandi) -> 8 (Bhaiwala) -> 5 (Aarti Chowk) -> 6 (PAU Gate 2)
        (7, 1,  1, 0.0),
        (7, 12, 2, 2.3),
        (7, 8,  3, 1.1),
        (7, 5,  4, 1.2),
        (7, 6,  5, 1.8)
    ]

    cursor.executemany(
        "INSERT INTO route_stops (route_id, stop_id, stop_order, distance_from_previous) VALUES (?, ?, ?, ?)",
        route_stops_data
    )

    # 5. Seed Schedules
    schedules_data = [
        # Route 101 departures
        (1, "06:00", "Mon-Sun"), (1, "06:45", "Mon-Sun"), (1, "07:30", "Mon-Sun"),
        (1, "08:15", "Mon-Sun"), (1, "09:00", "Mon-Sun"), (1, "10:30", "Mon-Sun"),
        (1, "12:00", "Mon-Sun"), (1, "14:00", "Mon-Sun"), (1, "16:00", "Mon-Sun"),
        (1, "17:30", "Mon-Sun"), (1, "18:45", "Mon-Sun"), (1, "20:15", "Mon-Sun"),
        (1, "21:30", "Mon-Sun"),

        # Route 102 departures
        (2, "06:15", "Mon-Sun"), (2, "07:00", "Mon-Sun"), (2, "07:45", "Mon-Sun"),
        (2, "08:30", "Mon-Sun"), (2, "09:30", "Mon-Sun"), (2, "11:00", "Mon-Sun"),
        (2, "13:00", "Mon-Sun"), (2, "15:00", "Mon-Sun"), (2, "17:00", "Mon-Sun"),
        (2, "18:15", "Mon-Sun"), (2, "19:30", "Mon-Sun"), (2, "21:00", "Mon-Sun"),

        # Route 103 departures
        (3, "06:30", "Mon-Sun"), (3, "07:30", "Mon-Sun"), (3, "08:45", "Mon-Sun"),
        (3, "10:00", "Mon-Sun"), (3, "12:30", "Mon-Sun"), (3, "14:30", "Mon-Sun"),
        (3, "16:30", "Mon-Sun"), (3, "18:00", "Mon-Sun"), (3, "19:45", "Mon-Sun"),

        # Route 104 departures
        (4, "05:45", "Mon-Sun"), (4, "06:45", "Mon-Sun"), (4, "07:45", "Mon-Sun"),
        (4, "08:45", "Mon-Sun"), (4, "11:30", "Mon-Sun"), (4, "14:30", "Mon-Sun"),
        (4, "17:15", "Mon-Sun"), (4, "19:00", "Mon-Sun"), (4, "21:00", "Mon-Sun"),

        # Route 105 departures
        (5, "07:00", "Mon-Sun"), (5, "08:00", "Mon-Sun"), (5, "09:15", "Mon-Sun"),
        (5, "11:15", "Mon-Sun"), (5, "13:30", "Mon-Sun"), (5, "16:15", "Mon-Sun"),
        (5, "18:00", "Mon-Sun"), (5, "20:00", "Mon-Sun"),

        # Route 106 departures
        (6, "06:00", "Mon-Sun"), (6, "07:15", "Mon-Sun"), (6, "08:30", "Mon-Sun"),
        (6, "10:15", "Mon-Sun"), (6, "13:00", "Mon-Sun"), (6, "15:30", "Mon-Sun"),
        (6, "17:45", "Mon-Sun"), (6, "19:30", "Mon-Sun"),

        # Route 107 departures
        (7, "07:15", "Mon-Sat"), (7, "07:45", "Mon-Sat"), (7, "08:15", "Mon-Sat"),
        (7, "08:45", "Mon-Sat"), (7, "09:15", "Mon-Sat"), (7, "13:30", "Mon-Sat"),
        (7, "16:00", "Mon-Sat"), (7, "17:15", "Mon-Sat"), (7, "18:30", "Mon-Sat")
    ]

    cursor.executemany(
        "INSERT INTO schedules (route_id, departure_time, operating_days) VALUES (?, ?, ?)",
        schedules_data
    )

    # 6. Seed Fares (Base Fare for route)
    fares_data = [
        (1, 25.0), # Route 101 full span
        (2, 20.0), # Route 102
        (3, 20.0), # Route 103
        (4, 30.0), # Route 104
        (5, 20.0), # Route 105
        (6, 20.0), # Route 106
        (7, 15.0)  # Route 107 (Student subsidized rate)
    ]
    cursor.executemany(
        "INSERT INTO fares (route_id, fare_amount) VALUES (?, ?)",
        fares_data
    )

    # 7. Seed Sample Announcements
    announcements_data = [
        (
            "Demo Mode Notice: Welcome to MAARGSETU Ludhiana Prototype",
            "This prototype uses curated sample transit networks for Ludhiana to demonstrate intelligent multimodal routing, transfer discovery, and schedule planning.",
            None
        ),
        (
            "Special Kisan Mela & University Shuttle Frequency",
            "Route 107 and Route 101 operate at an increased frequency of every 15 minutes during morning and evening rush hours for PAU campus commuters.",
            7
        ),
        (
            "Track Works & Flyover Maintenance Notice",
            "Temporary minor diversion on Route 103 near Gill Chowk bridge due to municipal resurfacing. Allow an extra 3 to 5 minutes travel buffer.",
            3
        ),
        (
            "Student Bus Concession Passes Now Integrable",
            "Students of PAU, GNDEC, and Government College can link university concession passes for flat 50% fare calculation in route results.",
            None
        )
    ]
    cursor.executemany(
        "INSERT INTO announcements (title, description, route_id) VALUES (?, ?, ?)",
        announcements_data
    )

    # 8. Seed Favourites for commuter user
    cursor.execute("INSERT INTO favourites (user_id, route_id) VALUES (2, 1)")
    cursor.execute("INSERT INTO favourites (user_id, route_id) VALUES (2, 7)")

    # 9. Seed Search History
    searches = [
        (2, "Ludhiana Junction Railway Station", "Punjab Agricultural University (PAU Gate 2)"),
        (2, "Amar Shaheed Sukhdev ISBT (Bus Stand)", "BRS Nagar Main Market"),
        (3, "Clock Tower (Ghanta Ghar)", "Westend Mall / Wave Cinema"),
        (3, "Samrala Chowk", "Sarabha Nagar Market (Kipps)")
    ]
    cursor.executemany(
        "INSERT INTO search_history (user_id, source, destination) VALUES (?, ?, ?)",
        searches
    )

    conn.commit()
    conn.close()
    print("Database seeding completed successfully.")

if __name__ == '__main__':
    seed_database()
