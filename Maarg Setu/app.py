import os
import sqlite3
from functools import wraps
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash

from config import Config
from database import get_db_connection, init_db
from seed_data import seed_database
from router import find_routes, haversine_distance

app = Flask(__name__)
app.config.from_object(Config)

# Ensure database is initialized and seeded on start
with app.app_context():
    init_db()
    seed_database()

# -------------------------------------------------------------
# AUTHENTICATION HELPERS & DECORATORS
# -------------------------------------------------------------

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            if request.path.startswith('/api/'):
                return jsonify({'error': 'Unauthorized. Please login.'}), 401
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login_view', next=request.path))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('user_role') != 'admin':
            if request.path.startswith('/api/'):
                return jsonify({'error': 'Forbidden. Admin privileges required.'}), 403
            flash('Administrator access required.', 'danger')
            return redirect(url_for('login_view'))
        return f(*args, **kwargs)
    return decorated_function

@app.context_processor
def inject_global_data():
    """Inject config, logged-in user, and announcements globally to templates."""
    user = None
    if 'user_id' in session:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, email, role FROM users WHERE id = ?", (session['user_id'],))
        user = cursor.fetchone()
        conn.close()
    
    return {
        'current_user': user,
        'config': Config
    }

# -------------------------------------------------------------
# PAGE VIEWS
# -------------------------------------------------------------

@app.route('/')
def home_view():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Fetch sample announcements
    cursor.execute("SELECT * FROM announcements ORDER BY created_at DESC LIMIT 4")
    announcements = cursor.fetchall()
    
    # Fetch featured routes
    cursor.execute("""
        SELECT r.*, 
               s_start.stop_name as start_stop_name, 
               s_end.stop_name as end_stop_name,
               (SELECT COUNT(*) FROM route_stops rs WHERE rs.route_id = r.id) as stops_count
        FROM bus_routes r
        JOIN bus_stops s_start ON r.start_stop_id = s_start.id
        JOIN bus_stops s_end ON r.end_stop_id = s_end.id
        LIMIT 6
    """)
    featured_routes = cursor.fetchall()
    
    # Fetch sample popular bus stops
    cursor.execute("SELECT * FROM bus_stops ORDER BY id ASC LIMIT 8")
    popular_stops = cursor.fetchall()

    conn.close()
    return render_template(
        'index.html',
        announcements=announcements,
        featured_routes=featured_routes,
        popular_stops=popular_stops
    )

@app.route('/find-routes')
def find_routes_view():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, stop_name, area, latitude, longitude FROM bus_stops ORDER BY stop_name ASC")
    all_stops = cursor.fetchall()
    conn.close()

    src = request.args.get('from', '')
    dst = request.args.get('to', '')
    pref = request.args.get('pref', 'recommended')

    return render_template('find_routes.html', all_stops=all_stops, initial_from=src, initial_to=dst, initial_pref=pref)

@app.route('/nearby-stops')
def nearby_stops_view():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT area FROM bus_stops ORDER BY area ASC")
    areas = [row['area'] for row in cursor.fetchall()]
    
    cursor.execute("SELECT * FROM bus_stops ORDER BY stop_name ASC")
    all_stops = cursor.fetchall()
    conn.close()
    return render_template('nearby_stops.html', areas=areas, all_stops=all_stops)

@app.route('/explore')
def explore_view():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT r.*, 
               s_start.stop_name as start_stop_name, 
               s_end.stop_name as end_stop_name,
               f.fare_amount,
               (SELECT COUNT(*) FROM route_stops rs WHERE rs.route_id = r.id) as stops_count
        FROM bus_routes r
        JOIN bus_stops s_start ON r.start_stop_id = s_start.id
        JOIN bus_stops s_end ON r.end_stop_id = s_end.id
        LEFT JOIN fares f ON f.route_id = r.id
        ORDER BY CAST(r.route_number AS INTEGER) ASC
    """)
    routes = cursor.fetchall()
    
    cursor.execute("SELECT * FROM bus_stops ORDER BY stop_name ASC")
    stops = cursor.fetchall()

    conn.close()
    return render_template('explore.html', routes=routes, stops=stops)

@app.route('/explore/route/<int:route_id>')
def route_detail_view(route_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT r.*, 
               s_start.stop_name as start_stop_name, s_start.area as start_area,
               s_end.stop_name as end_stop_name, s_end.area as end_area,
               f.fare_amount
        FROM bus_routes r
        JOIN bus_stops s_start ON r.start_stop_id = s_start.id
        JOIN bus_stops s_end ON r.end_stop_id = s_end.id
        LEFT JOIN fares f ON f.route_id = r.id
        WHERE r.id = ?
    """, (route_id,))
    route = cursor.fetchone()

    if not route:
        conn.close()
        flash('Route not found.', 'danger')
        return redirect(url_for('explore_view'))

    # Get stops in sequence
    cursor.execute("""
        SELECT rs.stop_order, rs.distance_from_previous,
               bs.id, bs.stop_name, bs.area, bs.latitude, bs.longitude, bs.facilities
        FROM route_stops rs
        JOIN bus_stops bs ON rs.stop_id = bs.id
        WHERE rs.route_id = ?
        ORDER BY rs.stop_order ASC
    """, (route_id,))
    stops_seq = cursor.fetchall()

    # Get schedules
    cursor.execute("SELECT departure_time, operating_days FROM schedules WHERE route_id = ? ORDER BY departure_time ASC", (route_id,))
    schedules = cursor.fetchall()

    conn.close()
    return render_template('route_detail.html', route=route, stops=stops_seq, schedules=schedules)

@app.route('/about')
def about_view():
    return render_template('about.html')

@app.route('/login', methods=['GET', 'POST'])
def login_view():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        if not email or not password:
            flash('Please provide both email and password.', 'warning')
            return render_template('login.html')

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['user_email'] = user['email']
            session['user_role'] = user['role']
            flash(f"Welcome back, {user['name']}!", 'success')
            
            next_url = request.args.get('next')
            if next_url and next_url.startswith('/'):
                return redirect(next_url)
            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard_view'))
            return redirect(url_for('dashboard_view'))
        else:
            flash('Invalid email address or password.', 'danger')

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register_view():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        if not name or not email or not password:
            flash('All fields are required.', 'warning')
            return render_template('register.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'warning')
            return render_template('register.html')

        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html')

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
        if cursor.fetchone():
            conn.close()
            flash('An account with this email already exists. Please log in.', 'info')
            return redirect(url_for('login_view'))

        password_hash = generate_password_hash(password)
        cursor.execute(
            "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, 'user')",
            (name, email, password_hash)
        )
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()

        # Automatically log user in
        session['user_id'] = user_id
        session['user_name'] = name
        session['user_email'] = email
        session['user_role'] = 'user'

        flash('Registration successful! Welcome to MAARGSETU.', 'success')
        return redirect(url_for('dashboard_view'))

    return render_template('register.html')

@app.route('/logout')
def logout_view():
    session.clear()
    flash('You have been securely logged out.', 'info')
    return redirect(url_for('home_view'))

@app.route('/dashboard')
@login_required
def dashboard_view():
    user_id = session['user_id']
    conn = get_db_connection()
    cursor = conn.cursor()

    # User profile
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()

    # Favourites
    cursor.execute("""
        SELECT f.id as fav_id, f.created_at as fav_created_at,
               r.*, 
               s_start.stop_name as start_stop_name, 
               s_end.stop_name as end_stop_name,
               (SELECT COUNT(*) FROM route_stops rs WHERE rs.route_id = r.id) as stops_count
        FROM favourites f
        JOIN bus_routes r ON f.route_id = r.id
        JOIN bus_stops s_start ON r.start_stop_id = s_start.id
        JOIN bus_stops s_end ON r.end_stop_id = s_end.id
        WHERE f.user_id = ?
        ORDER BY f.created_at DESC
    """, (user_id,))
    favourites = cursor.fetchall()

    # Recent Searches
    cursor.execute("""
        SELECT * FROM search_history 
        WHERE user_id = ? 
        ORDER BY searched_at DESC 
        LIMIT 10
    """, (user_id,))
    searches = cursor.fetchall()

    conn.close()
    return render_template('dashboard.html', user=user, favourites=favourites, searches=searches)

@app.route('/admin')
@admin_required
def admin_dashboard_view():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Stats
    cursor.execute("SELECT COUNT(*) as c FROM bus_stops")
    total_stops = cursor.fetchone()['c']

    cursor.execute("SELECT COUNT(*) as c FROM bus_routes")
    total_routes = cursor.fetchone()['c']

    cursor.execute("SELECT COUNT(*) as c FROM users")
    total_users = cursor.fetchone()['c']

    cursor.execute("SELECT COUNT(*) as c FROM search_history")
    total_searches = cursor.fetchone()['c']

    # Stops List
    cursor.execute("SELECT * FROM bus_stops ORDER BY id ASC")
    stops = cursor.fetchall()

    # Routes List
    cursor.execute("""
        SELECT r.*, 
               s_start.stop_name as start_name, 
               s_end.stop_name as end_name,
               (SELECT COUNT(*) FROM route_stops WHERE route_id = r.id) as stop_count
        FROM bus_routes r
        JOIN bus_stops s_start ON r.start_stop_id = s_start.id
        JOIN bus_stops s_end ON r.end_stop_id = s_end.id
        ORDER BY id ASC
    """)
    routes = cursor.fetchall()

    # Announcements
    cursor.execute("""
        SELECT a.*, r.route_number 
        FROM announcements a
        LEFT JOIN bus_routes r ON a.route_id = r.id
        ORDER BY a.created_at DESC
    """)
    announcements = cursor.fetchall()

    # Users List
    cursor.execute("SELECT id, name, email, role, created_at FROM users ORDER BY created_at DESC LIMIT 20")
    users = cursor.fetchall()

    # Search History Logs
    cursor.execute("""
        SELECT sh.*, u.name as user_name, u.email as user_email
        FROM search_history sh
        LEFT JOIN users u ON sh.user_id = u.id
        ORDER BY sh.searched_at DESC
        LIMIT 20
    """)
    search_logs = cursor.fetchall()

    conn.close()

    return render_template(
        'admin/dashboard.html',
        total_stops=total_stops,
        total_routes=total_routes,
        total_users=total_users,
        total_searches=total_searches,
        stops=stops,
        routes=routes,
        announcements=announcements,
        users=users,
        search_logs=search_logs
    )

# -------------------------------------------------------------
# REST API ENDPOINTS
# -------------------------------------------------------------

@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.get_json() or {}
    name = data.get('name', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not name or not email or not password:
        return jsonify({'error': 'Name, email, and password are required.'}), 400

    if len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters long.'}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
    if cursor.fetchone():
        conn.close()
        return jsonify({'error': 'An account with this email already exists.'}), 409

    cursor.execute(
        "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, 'user')",
        (name, email, generate_password_hash(password))
    )
    conn.commit()
    user_id = cursor.lastrowid
    conn.close()

    session['user_id'] = user_id
    session['user_name'] = name
    session['user_email'] = email
    session['user_role'] = 'user'

    return jsonify({
        'success': True,
        'message': 'Registration successful',
        'user': {'id': user_id, 'name': name, 'email': email, 'role': 'user'}
    }), 201

@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json() or {}
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not email or not password:
        return jsonify({'error': 'Email and password are required.'}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()
    conn.close()

    if not user or not check_password_hash(user['password_hash'], password):
        return jsonify({'error': 'Invalid email or password.'}), 401

    session['user_id'] = user['id']
    session['user_name'] = user['name']
    session['user_email'] = user['email']
    session['user_role'] = user['role']

    return jsonify({
        'success': True,
        'message': 'Login successful',
        'user': {
            'id': user['id'],
            'name': user['name'],
            'email': user['email'],
            'role': user['role']
        }
    })

@app.route('/api/logout', methods=['POST'])
def api_logout():
    session.clear()
    return jsonify({'success': True, 'message': 'Logged out successfully.'})

@app.route('/api/user/status', methods=['GET'])
def api_user_status():
    if 'user_id' in session:
        return jsonify({
            'logged_in': True,
            'user': {
                'id': session['user_id'],
                'name': session.get('user_name'),
                'email': session.get('user_email'),
                'role': session.get('user_role')
            }
        })
    return jsonify({'logged_in': False})

@app.route('/api/stops', methods=['GET'])
def api_get_stops():
    query = request.args.get('q', '').strip()
    area = request.args.get('area', '').strip()

    conn = get_db_connection()
    cursor = conn.cursor()

    sql = "SELECT * FROM bus_stops WHERE 1=1"
    params = []

    if query:
        sql += " AND (stop_name LIKE ? OR area LIKE ?)"
        params.extend([f"%{query}%", f"%{query}%"])
    if area:
        sql += " AND area = ?"
        params.append(area)

    sql += " ORDER BY stop_name ASC"
    cursor.execute(sql, params)
    stops = [dict(row) for row in cursor.fetchall()]
    conn.close()

    return jsonify({'success': True, 'count': len(stops), 'stops': stops})

@app.route('/api/stops/<int:stop_id>', methods=['GET'])
def api_get_stop(stop_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM bus_stops WHERE id = ?", (stop_id,))
    stop = cursor.fetchone()

    if not stop:
        conn.close()
        return jsonify({'error': 'Stop not found'}), 404

    # Also find routes serving this stop
    cursor.execute("""
        SELECT r.id, r.route_number, r.route_name, r.color_code, rs.stop_order
        FROM route_stops rs
        JOIN bus_routes r ON rs.route_id = r.id
        WHERE rs.stop_id = ?
        ORDER BY CAST(r.route_number AS INTEGER) ASC
    """, (stop_id,))
    serving_routes = [dict(row) for row in cursor.fetchall()]

    conn.close()
    result = dict(stop)
    result['serving_routes'] = serving_routes
    return jsonify({'success': True, 'stop': result})

@app.route('/api/stops/nearby', methods=['GET'])
def api_get_nearby_stops():
    lat = request.args.get('lat', type=float)
    lon = request.args.get('lon', type=float)
    radius = request.args.get('radius_km', default=5.0, type=float)

    if lat is None or lon is None:
        return jsonify({'error': 'Coordinates lat and lon are required.'}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM bus_stops")
    all_stops = cursor.fetchall()

    nearby = []
    for s in all_stops:
        dist = haversine_distance(lat, lon, s['latitude'], s['longitude'])
        if dist <= radius:
            item = dict(s)
            item['distance_km'] = dist
            
            # Find routes passing through this stop
            cursor.execute("""
                SELECT r.id, r.route_number, r.route_name, r.color_code
                FROM route_stops rs
                JOIN bus_routes r ON rs.route_id = r.id
                WHERE rs.stop_id = ?
            """, (s['id'],))
            item['serving_routes'] = [dict(r) for r in cursor.fetchall()]
            nearby.append(item)

    conn.close()
    nearby.sort(key=lambda x: x['distance_km'])

    return jsonify({
        'success': True,
        'center': {'latitude': lat, 'longitude': lon},
        'radius_km': radius,
        'count': len(nearby),
        'stops': nearby
    })

@app.route('/api/routes', methods=['GET'])
def api_get_routes():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT r.*, 
               s_start.stop_name as start_stop_name, 
               s_end.stop_name as end_stop_name,
               f.fare_amount,
               (SELECT COUNT(*) FROM route_stops WHERE route_id = r.id) as stops_count
        FROM bus_routes r
        JOIN bus_stops s_start ON r.start_stop_id = s_start.id
        JOIN bus_stops s_end ON r.end_stop_id = s_end.id
        LEFT JOIN fares f ON f.route_id = r.id
        ORDER BY CAST(r.route_number AS INTEGER) ASC
    """)
    routes = [dict(row) for row in cursor.fetchall()]
    conn.close()

    return jsonify({'success': True, 'count': len(routes), 'routes': routes})

@app.route('/api/routes/<int:route_id>', methods=['GET'])
def api_get_route(route_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT r.*, 
               s_start.stop_name as start_stop_name, s_start.latitude as start_lat, s_start.longitude as start_lon,
               s_end.stop_name as end_stop_name, s_end.latitude as end_lat, s_end.longitude as end_lon,
               f.fare_amount
        FROM bus_routes r
        JOIN bus_stops s_start ON r.start_stop_id = s_start.id
        JOIN bus_stops s_end ON r.end_stop_id = s_end.id
        LEFT JOIN fares f ON f.route_id = r.id
        WHERE r.id = ?
    """, (route_id,))
    route = cursor.fetchone()

    if not route:
        conn.close()
        return jsonify({'error': 'Route not found'}), 404

    cursor.execute("""
        SELECT rs.stop_order, rs.distance_from_previous,
               bs.id, bs.stop_name, bs.area, bs.latitude, bs.longitude, bs.facilities
        FROM route_stops rs
        JOIN bus_stops bs ON rs.stop_id = bs.id
        WHERE rs.route_id = ?
        ORDER BY rs.stop_order ASC
    """, (route_id,))
    stops = [dict(row) for row in cursor.fetchall()]

    cursor.execute("SELECT departure_time, operating_days FROM schedules WHERE route_id = ? ORDER BY departure_time ASC", (route_id,))
    schedules = [dict(row) for row in cursor.fetchall()]

    conn.close()

    res = dict(route)
    res['stops'] = stops
    res['schedules'] = schedules
    return jsonify({'success': True, 'route': res})

@app.route('/api/search-routes', methods=['POST'])
def api_search_routes():
    data = request.get_json() or {}
    source = data.get('source', '').strip()
    destination = data.get('destination', '').strip()
    departure_time = data.get('departure_time', '08:30').strip()
    preference = data.get('preference', 'recommended').strip()

    if not source or not destination:
        return jsonify({'error': 'Both source and destination are required.'}), 400

    # Execute graph routing
    result = find_routes(source, destination, departure_time, preference)

    # Save to search_history if user is logged in
    user_id = session.get('user_id')
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO search_history (user_id, source, destination) VALUES (?, ?, ?)",
            (user_id, source, destination)
        )
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error saving search history: {e}")

    return jsonify(result)

@app.route('/api/favourites', methods=['GET', 'POST'])
@login_required
def api_favourites():
    user_id = session['user_id']
    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == 'POST':
        data = request.get_json() or {}
        route_id = data.get('route_id')
        if not route_id:
            conn.close()
            return jsonify({'error': 'route_id is required.'}), 400

        try:
            cursor.execute(
                "INSERT INTO favourites (user_id, route_id) VALUES (?, ?)",
                (user_id, route_id)
            )
            conn.commit()
            fav_id = cursor.lastrowid
            conn.close()
            return jsonify({'success': True, 'message': 'Route added to favourites.', 'id': fav_id}), 201
        except sqlite3.IntegrityError:
            conn.close()
            return jsonify({'message': 'Route is already in your favourites.'}), 200

    # GET favourites
    cursor.execute("""
        SELECT f.id as fav_id, f.created_at,
               r.*, s_start.stop_name as start_stop, s_end.stop_name as end_stop
        FROM favourites f
        JOIN bus_routes r ON f.route_id = r.id
        JOIN bus_stops s_start ON r.start_stop_id = s_start.id
        JOIN bus_stops s_end ON r.end_stop_id = s_end.id
        WHERE f.user_id = ?
        ORDER BY f.created_at DESC
    """, (user_id,))
    favs = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify({'success': True, 'favourites': favs})

@app.route('/api/favourites/<int:route_id>', methods=['DELETE'])
@login_required
def api_delete_favourite(route_id):
    user_id = session['user_id']
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM favourites WHERE user_id = ? AND (route_id = ? OR id = ?)", (user_id, route_id, route_id))
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': 'Removed from favourites.'})

@app.route('/api/history', methods=['GET'])
@login_required
def api_history():
    user_id = session['user_id']
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM search_history 
        WHERE user_id = ? 
        ORDER BY searched_at DESC 
        LIMIT 20
    """, (user_id,))
    history = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify({'success': True, 'history': history})

@app.route('/api/announcements', methods=['GET'])
def api_get_announcements():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT a.*, r.route_number, r.route_name
        FROM announcements a
        LEFT JOIN bus_routes r ON a.route_id = r.id
        ORDER BY a.created_at DESC
    """)
    announcements = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify({'success': True, 'announcements': announcements})

# -------------------------------------------------------------
# ADMIN REST APIS
# -------------------------------------------------------------

@app.route('/api/admin/stops', methods=['POST'])
@admin_required
def api_admin_add_stop():
    data = request.get_json() or {}
    name = data.get('stop_name', '').strip()
    area = data.get('area', '').strip()
    lat = data.get('latitude')
    lon = data.get('longitude')
    facilities = data.get('facilities', 'Shelter, Seating')

    if not name or not area or lat is None or lon is None:
        return jsonify({'error': 'stop_name, area, latitude, and longitude are required.'}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO bus_stops (stop_name, area, latitude, longitude, facilities) VALUES (?, ?, ?, ?, ?)",
        (name, area, float(lat), float(lon), facilities)
    )
    conn.commit()
    stop_id = cursor.lastrowid
    conn.close()

    return jsonify({'success': True, 'message': 'Bus stop added successfully', 'id': stop_id}), 201

@app.route('/api/admin/stops/<int:stop_id>', methods=['PUT', 'DELETE'])
@admin_required
def api_admin_manage_stop(stop_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == 'DELETE':
        # Check if stop is used in routes
        cursor.execute("SELECT COUNT(*) as c FROM route_stops WHERE stop_id = ?", (stop_id,))
        count = cursor.fetchone()['c']
        if count > 0:
            conn.close()
            return jsonify({'error': f'Cannot delete stop: it is currently part of {count} bus route(s). Remove it from those routes first.'}), 400

        cursor.execute("DELETE FROM bus_stops WHERE id = ?", (stop_id,))
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Bus stop deleted successfully'})

    # PUT update
    data = request.get_json() or {}
    name = data.get('stop_name', '').strip()
    area = data.get('area', '').strip()
    lat = data.get('latitude')
    lon = data.get('longitude')
    facilities = data.get('facilities', '')

    cursor.execute("""
        UPDATE bus_stops
        SET stop_name = COALESCE(?, stop_name),
            area = COALESCE(?, area),
            latitude = COALESCE(?, latitude),
            longitude = COALESCE(?, longitude),
            facilities = COALESCE(?, facilities)
        WHERE id = ?
    """, (name or None, area or None, float(lat) if lat is not None else None, float(lon) if lon is not None else None, facilities or None, stop_id))
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': 'Bus stop updated successfully'})

@app.route('/api/admin/routes', methods=['POST'])
@admin_required
def api_admin_add_route():
    data = request.get_json() or {}
    route_num = data.get('route_number', '').strip()
    route_name = data.get('route_name', '').strip()
    start_id = data.get('start_stop_id')
    end_id = data.get('end_stop_id')
    duration = data.get('estimated_duration', 30)
    op_start = data.get('operating_start', '06:00')
    op_end = data.get('operating_end', '22:00')
    color = data.get('color_code', '#2563eb')
    stops = data.get('stops', [])  # list of stop_ids in order

    if not route_num or not route_name or not start_id or not end_id:
        return jsonify({'error': 'route_number, route_name, start_stop_id, and end_stop_id are required.'}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO bus_routes (route_number, route_name, start_stop_id, end_stop_id, estimated_duration, operating_start, operating_end, color_code)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (route_num, route_name, start_id, end_id, duration, op_start, op_end, color))
        route_id = cursor.lastrowid

        # Insert route fare
        cursor.execute("INSERT INTO fares (route_id, fare_amount) VALUES (?, ?)", (route_id, 20.0))

        # Insert stops if provided
        if stops:
            for order, sid in enumerate(stops, 1):
                cursor.execute(
                    "INSERT INTO route_stops (route_id, stop_id, stop_order, distance_from_previous) VALUES (?, ?, ?, 2.0)",
                    (route_id, sid, order)
                )

        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Route created successfully', 'id': route_id}), 201
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({'error': f"Route number '{route_num}' already exists."}), 409

@app.route('/api/admin/routes/<int:route_id>', methods=['PUT', 'DELETE'])
@admin_required
def api_admin_manage_route(route_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == 'DELETE':
        cursor.execute("DELETE FROM bus_routes WHERE id = ?", (route_id,))
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Route deleted successfully'})

    data = request.get_json() or {}
    cursor.execute("""
        UPDATE bus_routes
        SET route_name = COALESCE(?, route_name),
            estimated_duration = COALESCE(?, estimated_duration),
            operating_start = COALESCE(?, operating_start),
            operating_end = COALESCE(?, operating_end),
            color_code = COALESCE(?, color_code)
        WHERE id = ?
    """, (data.get('route_name'), data.get('estimated_duration'), data.get('operating_start'), data.get('operating_end'), data.get('color_code'), route_id))
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': 'Route updated successfully'})

@app.route('/api/admin/announcements', methods=['POST'])
@admin_required
def api_admin_add_announcement():
    data = request.get_json() or {}
    title = data.get('title', '').strip()
    description = data.get('description', '').strip()
    route_id = data.get('route_id') or None

    if not title or not description:
        return jsonify({'error': 'Title and description are required.'}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO announcements (title, description, route_id) VALUES (?, ?, ?)",
        (title, description, route_id)
    )
    conn.commit()
    ann_id = cursor.lastrowid
    conn.close()

    return jsonify({'success': True, 'message': 'Announcement created', 'id': ann_id}), 201

@app.route('/api/admin/announcements/<int:ann_id>', methods=['DELETE'])
@admin_required
def api_admin_delete_announcement(ann_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM announcements WHERE id = ?", (ann_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': 'Announcement deleted successfully'})

@app.route('/api/admin/stats', methods=['GET'])
@admin_required
def api_admin_stats():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) as c FROM bus_stops")
    total_stops = cursor.fetchone()['c']

    cursor.execute("SELECT COUNT(*) as c FROM bus_routes")
    total_routes = cursor.fetchone()['c']

    cursor.execute("SELECT COUNT(*) as c FROM users")
    total_users = cursor.fetchone()['c']

    cursor.execute("SELECT COUNT(*) as c FROM search_history")
    total_searches = cursor.fetchone()['c']

    # Popular search destinations
    cursor.execute("""
        SELECT destination, COUNT(*) as count 
        FROM search_history 
        GROUP BY destination 
        ORDER BY count DESC 
        LIMIT 5
    """)
    popular_destinations = [dict(r) for r in cursor.fetchall()]

    # Routes by stop count
    cursor.execute("""
        SELECT r.route_number, COUNT(rs.stop_id) as stop_count
        FROM bus_routes r
        LEFT JOIN route_stops rs ON r.id = rs.route_id
        GROUP BY r.id
        ORDER BY CAST(r.route_number AS INTEGER) ASC
    """)
    route_stop_distribution = [dict(r) for r in cursor.fetchall()]

    conn.close()

    return jsonify({
        'success': True,
        'summary': {
            'total_stops': total_stops,
            'total_routes': total_routes,
            'total_users': total_users,
            'total_searches': total_searches
        },
        'popular_destinations': popular_destinations,
        'route_stop_distribution': route_stop_distribution
    })

# -------------------------------------------------------------
# APPLICATION ENTRYPOINT
# -------------------------------------------------------------

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"============================================================")
    print(f" MAARGSETU Public Transport & Intelligent Route Finder")
    print(f" Tagline: Connecting Routes, Empowering Journeys.")
    print(f" Demo City: Ludhiana, Punjab, India")
    print(f" Server running on http://127.0.0.1:{port}")
    print(f" Admin Credentials: admin@maargsetu.in / adminpassword123")
    print(f" Commuter Credentials: commuter@maargsetu.in / userpassword123")
    print(f"============================================================")
    app.run(host='0.0.0.0', port=port, debug=True)
