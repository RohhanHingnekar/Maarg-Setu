# MAARGSETU (मार्गसेतु)
### Smart Public Transport & Intelligent Route Finder
**Tagline: Connecting Routes, Empowering Journeys.**

> **Notice:** MAARGSETU is an end-to-end hackathon prototype designed primarily for Indian cities. It currently models a comprehensive demonstration transit network for **Ludhiana, Punjab, India** featuring 20 interconnected bus stops, 7 active bus corridors with transfer hubs, stage fare slabs, and timetable frequencies.

---

## 🚀 Key Features

1. **Smart Multimodal Route Finder (Core Feature)**:
   - Uses graph-based routing algorithms to calculate optimal transit journeys.
   - Evaluates both **direct bus lines** and **1-transfer / 2-transfer interchange connections**.
   - Computes estimated travel duration, intermediate stops, distance, and stage fare (₹10 - ₹25).
   - Generates 4 distinct categorized choices:
     - 🌟 **Recommended Route** (Best balance of speed and convenience)
     - ⚡ **Fastest Route** (Minimum travel duration)
     - 🔄 **Fewest Transfers** (Direct or least bus changes)
     - 💰 **Lowest Fare** (Most economical transit path)
     - ♿ **Wheelchair Accessible Route** (Stops with verified ramps)
   - Step-by-step turn-by-turn boarding instructions.

2. **Interactive Maps (Leaflet.js & OpenStreetMap)**:
   - Dynamic map rendering with colored polylines for each route leg.
   - Custom distinct map pins:
     - 🟢 **Origin Stop** (Green pin)
     - 🔴 **Destination Stop** (Red pin)
     - 🟠 **Transfer Hub** (Amber interchange badge)
     - 🔵 **Intermediate Stops** (Interactive clickable markers)
   - Real-time GPS location pin with animated pulsing ripple effect.

3. **Nearby Bus Stops & Proximity Radar**:
   - Detects user's real-time browser GPS coordinates via Geolocation API.
   - Computes exact walking distance (km/meters) using the **Haversine formula**.
   - Adjustable radius circle (2 km, 5 km, 8 km, 12 km).
   - Manual city area/colony fallback if geolocation is denied or unavailable.

4. **Bus Route Explorer & Timetables**:
   - Complete catalog of city bus routes.
   - Stop sequence directory with inter-stop distances.
   - Daily timetable schedule departures.
   - Real-time text filtering by route number, corridor name, or street landmark.

5. **User Accounts & Personal Transit Dashboard**:
   - User registration and login with secure password hashing (`Werkzeug`).
   - Session management and role-based permissions (`user` vs `admin`).
   - Bookmark and save frequently used routes to **Favourites**.
   - Automatic query recording in **Search History** with 1-click repeat search.

6. **Full-Featured Administrator Portal**:
   - Summary metric widgets (Total Stops, Active Lines, Users, Query Logs).
   - Interactive **Chart.js** data visualizations (Most searched destinations & Route stop distributions).
   - Complete CRUD operations for **Bus Stops** (Add modal, Edit modal, Delete with route-dependency protection).
   - Complete CRUD for **Bus Routes** (Add route, Assign terminals, Operating windows, Colors).
   - Public **Announcements & Notices** manager.
   - Passenger query logs and user audit records.

7. **Multilingual (English & Hindi) & Accessibility**:
   - Instant language switch between **English** and **हिन्दी** via a persistent top navbar toggle.
   - **Browser Voice Search (Web Speech API)**: Tap the microphone icon next to search inputs to speak your bus stop in English or Hindi.
   - Large readable text, high contrast ratios, semantic ARIA labels, and keyboard-accessible navigation.

---

## 🛠️ Technology Stack

- **Backend**: Python 3.12+, Flask 3.x, REST APIs
- **Database**: SQLite3 (`maargsetu.db`)
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla ES6+), Bootstrap 5.3.3, Bootstrap Icons
- **Mapping**: Leaflet.js 1.9.4, OpenStreetMap Tile Servers
- **Analytics & Charts**: Chart.js 4.4
- **Browser APIs**: Web Speech API (`SpeechRecognition`), HTML5 Geolocation API, Web Storage API (`localStorage`)

---

## 📁 Project Directory Structure

```
d:\Maarg Setu\
│
├── app.py                     # Main Flask web application, views & REST APIs
├── config.py                  # App configuration & demo settings
├── database.py                # SQLite schema definition, foreign keys & connection helper
├── router.py                  # Graph transit routing algorithm (Dijkstra/multi-criteria)
├── seed_data.py               # Seed data for Ludhiana bus network
├── requirements.txt           # Python package requirements
├── README.md                  # Project documentation
├── maargsetu.db               # SQLite database file
│
├── static/
│   ├── css/
│   │   └── style.css          # Custom startup UI design system & responsive styling
│   ├── js/
│   │   ├── app.js             # Global i18n dictionary, voice search, toasts
│   │   ├── route_finder.js    # Smart Route Finder & Leaflet interactive map logic
│   │   ├── nearby_stops.js    # Geolocation, Haversine proximity & radius map
│   │   ├── route_explorer.js  # Bus route and stop search filtering
│   │   └── admin.js           # Admin Chart.js charts & CRUD API integrations
│   └── img/
│       ├── logo.svg           # MAARGSETU Road + Pin + Connection SVG logo
│       └── bus-hero.svg       # Modern Indian city transport illustration SVG
│
└── templates/
    ├── base.html              # Base HTML layout with navbar, footer & banner
    ├── index.html             # Homepage with hero search, impact, & features
    ├── find_routes.html       # Smart Route Finder & Journey Planner
    ├── nearby_stops.html      # Dedicated Nearby Stops Explorer with GPS
    ├── explore.html           # Bus Route Explorer & Stop Directory
    ├── route_detail.html      # Single Route Stop Sequence & Schedule View
    ├── about.html             # About MAARGSETU & Social Impact
    ├── login.html             # User Login
    ├── register.html          # User Registration
    ├── dashboard.html         # Passenger Dashboard (Favourites & History)
    └── admin/
        └── dashboard.html     # Administrator Portal (CRUD & Chart.js)
```

---

## ⚙️ Installation & Running Locally

### 1. Prerequisites
Ensure Python 3.10+ is installed on your machine.

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```
*(Dependencies: `flask`, `werkzeug`)*

### 3. Initialize & Seed Database
The database seeds automatically on first run, or you can manually initialize it:
```bash
python seed_data.py
```

### 4. Start the Web Server
```bash
python app.py
```
Open your browser and navigate to:
```
http://127.0.0.1:5000
```

---

## 🔑 Pre-Configured Demo Test Accounts

| Role | Email | Password | Privileges |
|------|-------|----------|------------|
| **System Administrator** | `admin@maargsetu.in` | `adminpassword123` | Full access to Admin Portal, CRUD operations, Announcements |
| **Commuter User** | `commuter@maargsetu.in` | `userpassword123` | Saved favourites, personal search history, profile |
| **Student User** | `student@maargsetu.in` | `student123` | Route planning, bookmarks |

*(A 1-click **"Fill"** button is provided on the Login page for instant test evaluation!)*

---

## 📡 REST API Reference

### Public APIs
- `GET /api/stops` - List all stops or search by query (`?q=...` or `?area=...`)
- `GET /api/stops/<id>` - Retrieve stop details and passing bus routes
- `GET /api/stops/nearby?lat=...&lon=...&radius_km=...` - Find nearby stops using Haversine calculation
- `GET /api/routes` - List all active bus routes
- `GET /api/routes/<id>` - Retrieve route details, full stop sequence, and timetables
- `POST /api/search-routes` - Execute intelligent route search
  - Payload: `{"source": "...", "destination": "...", "departure_time": "08:30", "preference": "recommended"}`
- `GET /api/announcements` - List active transit announcements

### Authenticated Passenger APIs
- `POST /api/register` - Register a new user account
- `POST /api/login` - User login session
- `POST /api/logout` - Clear user session
- `GET /api/favourites` - Retrieve user's saved favourite routes
- `POST /api/favourites` - Add a route to user favourites (`{"route_id": 1}`)
- `DELETE /api/favourites/<id>` - Remove route from favourites
- `GET /api/history` - Retrieve user's recent search queries

### Administrator APIs (`role == 'admin'`)
- `POST /api/admin/stops` - Add a new bus stop
- `PUT /api/admin/stops/<id>` - Update stop details
- `DELETE /api/admin/stops/<id>` - Delete stop (prevents deletion if assigned to routes)
- `POST /api/admin/routes` - Create a new bus route
- `PUT /api/admin/routes/<id>` - Update bus route details
- `DELETE /api/admin/routes/<id>` - Delete bus route
- `POST /api/admin/announcements` - Publish a new transit advisory notice
- `DELETE /api/admin/announcements/<id>` - Delete announcement
- `GET /api/admin/stats` - Summary counts and chart analytics data

---

## 🏆 Prototype Verification Checklist

- [x] Responsive layout tested on desktop, tablet, and mobile breakpoints.
- [x] Fully functioning graph routing engine returning meaningful multi-criteria routes from SQLite.
- [x] Both direct and transfer routes with transfer penalties and stage fares.
- [x] Interactive Leaflet map with OpenStreetMap tiles, custom marker pins, and colored polylines.
- [x] Browser Speech Recognition (Voice search) with visual microphone indicator.
- [x] Browser Geolocation API integration with automatic fallback to area selection.
- [x] Bilingual i18n support (English & Hindi) with instant toggle.
- [x] Persistent Favourites and Search History for logged-in users.
- [x] Complete Admin Dashboard with Chart.js analytics and CRUD for stops, routes, and announcements.
- [x] Zero broken buttons, dead links, or simulated fake real-time tracking.
