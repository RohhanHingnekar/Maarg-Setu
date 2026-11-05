import math
from datetime import datetime, timedelta
from database import get_db_connection

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate the great-circle distance between two points in kilometers."""
    R = 6371.0  # Earth radius in kilometers
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = math.sin(delta_phi / 2.0)**2 + \
        math.cos(phi1) * math.cos(phi2) * \
        math.sin(delta_lambda / 2.0)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return round(R * c, 2)

def get_stop_by_id_or_name(cursor, query):
    """Retrieve a stop record by ID or partial/exact stop name."""
    if isinstance(query, int) or (isinstance(query, str) and query.isdigit()):
        cursor.execute("SELECT * FROM bus_stops WHERE id = ?", (int(query),))
        return cursor.fetchone()
    
    clean_query = query.strip()
    cursor.execute(
        "SELECT * FROM bus_stops WHERE stop_name LIKE ? OR area LIKE ? LIMIT 1",
        (f"%{clean_query}%", f"%{clean_query}%")
    )
    return cursor.fetchone()

def get_next_departure(cursor, route_id, current_time_str="08:30"):
    """Find the next scheduled departure time for a route after a given time."""
    cursor.execute(
        "SELECT departure_time FROM schedules WHERE route_id = ? ORDER BY departure_time ASC",
        (route_id,)
    )
    schedules = [row['departure_time'] for row in cursor.fetchall()]
    if not schedules:
        return "Every 15-20 mins"

    for dep in schedules:
        if dep >= current_time_str:
            return dep
    # If late at night, return first morning bus
    return f"{schedules[0]} (Tomorrow)"

def calculate_leg_metrics(cursor, route_id, from_stop_id, to_stop_id):
    """
    Calculate distance, duration, fare, and stop sequence between two stops along a route.
    Handles both forward and reverse traversals along the route.
    """
    cursor.execute("""
        SELECT rs.stop_id, rs.stop_order, rs.distance_from_previous,
               bs.stop_name, bs.area, bs.latitude, bs.longitude, bs.facilities
        FROM route_stops rs
        JOIN bus_stops bs ON rs.stop_id = bs.id
        WHERE rs.route_id = ?
        ORDER BY rs.stop_order ASC
    """, (route_id,))
    
    all_stops = cursor.fetchall()
    stop_ids = [s['stop_id'] for s in all_stops]

    if from_stop_id not in stop_ids or to_stop_id not in stop_ids:
        return None

    from_idx = stop_ids.index(from_stop_id)
    to_idx = stop_ids.index(to_stop_id)

    if from_idx == to_idx:
        return None

    is_reverse = from_idx > to_idx
    if not is_reverse:
        sub_sequence = all_stops[from_idx:to_idx + 1]
    else:
        sub_sequence = list(reversed(all_stops[to_idx:from_idx + 1]))

    # Calculate distance
    total_dist = 0.0
    for i in range(1, len(sub_sequence)):
        d = sub_sequence[i]['distance_from_previous']
        if d <= 0:
            # Fallback to haversine distance
            d = haversine_distance(
                sub_sequence[i-1]['latitude'], sub_sequence[i-1]['longitude'],
                sub_sequence[i]['latitude'], sub_sequence[i]['longitude']
            )
        total_dist += d

    total_dist = round(max(total_dist, 0.8), 1)

    # City transit speed: 20 km/h (3.0 mins/km) + 1.2 min dwell time per stop
    stops_count = len(sub_sequence) - 1
    duration = int(round(total_dist * 2.8 + stops_count * 1.5))
    duration = max(duration, 5)

    # Calculate fare based on distance slab
    if total_dist <= 3.0:
        fare = 10.0
    elif total_dist <= 7.0:
        fare = 15.0
    elif total_dist <= 12.0:
        fare = 20.0
    else:
        fare = 25.0

    # Route info
    cursor.execute("SELECT * FROM bus_routes WHERE id = ?", (route_id,))
    route_info = cursor.fetchone()

    # Wheelchair accessibility check
    all_accessible = all(
        'Wheelchair' in (s['facilities'] or '')
        for s in [sub_sequence[0], sub_sequence[-1]]
    )

    leg = {
        'route_id': route_id,
        'route_number': route_info['route_number'],
        'route_name': route_info['route_name'],
        'color_code': route_info['color_code'] or '#2563eb',
        'from_stop': {
            'id': sub_sequence[0]['stop_id'],
            'name': sub_sequence[0]['stop_name'],
            'area': sub_sequence[0]['area'],
            'lat': sub_sequence[0]['latitude'],
            'lon': sub_sequence[0]['longitude'],
            'facilities': sub_sequence[0]['facilities']
        },
        'to_stop': {
            'id': sub_sequence[-1]['stop_id'],
            'name': sub_sequence[-1]['stop_name'],
            'area': sub_sequence[-1]['area'],
            'lat': sub_sequence[-1]['latitude'],
            'lon': sub_sequence[-1]['longitude'],
            'facilities': sub_sequence[-1]['facilities']
        },
        'stops_count': stops_count,
        'distance_km': total_dist,
        'duration_mins': duration,
        'fare': fare,
        'is_accessible': all_accessible,
        'stops': [
            {
                'id': s['stop_id'],
                'name': s['stop_name'],
                'area': s['area'],
                'lat': s['latitude'],
                'lon': s['longitude'],
                'order': s['stop_order'],
                'facilities': s['facilities']
            }
            for s in sub_sequence
        ]
    }
    return leg

def build_route_result(legs, departure_time_str, cursor):
    """Assemble individual legs into a complete journey option with instructions."""
    total_duration = sum(l['duration_mins'] for l in legs)
    total_distance = round(sum(l['distance_km'] for l in legs), 1)
    total_fare = sum(l['fare'] for l in legs)
    num_transfers = len(legs) - 1
    total_stops = sum(l['stops_count'] for l in legs)

    # Add transfer buffer (8 minutes per transfer)
    transfer_wait_mins = num_transfers * 8
    total_duration += transfer_wait_mins

    # Extract all coordinate points for Leaflet polyline
    all_coordinates = []
    all_stops_seq = []
    for leg_idx, leg in enumerate(legs):
        for s_idx, st in enumerate(leg['stops']):
            if leg_idx > 0 and s_idx == 0:
                continue  # Avoid duplicating interchange stop in continuous sequence
            all_coordinates.append([st['lat'], st['lon']])
            all_stops_seq.append(st)

    # Build human-readable step-by-step instructions
    instructions = []
    first_leg = legs[0]
    first_dep = get_next_departure(cursor, first_leg['route_id'], departure_time_str)

    step_num = 1
    instructions.append({
        'step': step_num,
        'type': 'walk_start',
        'icon': 'geo-alt-fill',
        'title': f"Arrive at {first_leg['from_stop']['name']}",
        'detail': f"Locate platform/shelter in {first_leg['from_stop']['area']}. Next departure at ~{first_dep}."
    })
    step_num += 1

    for idx, leg in enumerate(legs):
        instructions.append({
            'step': step_num,
            'type': 'board',
            'icon': 'bus-front-fill',
            'color': leg['color_code'],
            'title': f"Board Route {leg['route_number']} - {leg['route_name']}",
            'detail': f"Ride {leg['stops_count']} stops ({leg['distance_km']} km, ~{leg['duration_mins']} mins). Ticket fare: ₹{int(leg['fare'])}.",
            'route_number': leg['route_number'],
            'from_stop': leg['from_stop']['name'],
            'to_stop': leg['to_stop']['name'],
            'intermediate_stops': [s['name'] for s in leg['stops'][1:-1]]
        })
        step_num += 1

        if idx < len(legs) - 1:
            next_leg = legs[idx + 1]
            instructions.append({
                'step': step_num,
                'type': 'transfer',
                'icon': 'arrow-left-right',
                'title': f"Transfer at {leg['to_stop']['name']}",
                'detail': f"Alight here. Switch to Route {next_leg['route_number']}. Allow ~8 mins transfer window."
            })
            step_num += 1

    last_leg = legs[-1]
    instructions.append({
        'step': step_num,
        'type': 'arrive',
        'icon': 'flag-fill',
        'title': f"Arrive at {last_leg['to_stop']['name']}",
        'detail': f"Destination reached in {last_leg['to_stop']['area']}. Journey complete!"
    })

    # Route summary badge text
    if num_transfers == 0:
        transfer_text = "Direct Bus (0 Transfers)"
    elif num_transfers == 1:
        transfer_text = "1 Bus Transfer"
    else:
        transfer_text = f"{num_transfers} Transfers"

    # Overall accessibility
    accessible = all(leg['is_accessible'] for leg in legs)

    return {
        'total_duration': total_duration,
        'total_distance': total_distance,
        'total_fare': int(total_fare),
        'num_transfers': num_transfers,
        'transfer_text': transfer_text,
        'total_stops': total_stops,
        'accessible': accessible,
        'first_departure': first_dep,
        'primary_route_number': legs[0]['route_number'],
        'route_summary': " -> ".join([f"Route {l['route_number']}" for l in legs]),
        'legs': legs,
        'coordinates': all_coordinates,
        'stops': all_stops_seq,
        'instructions': instructions,
        'source_stop': legs[0]['from_stop'],
        'destination_stop': legs[-1]['to_stop'],
        'transfer_stops': [leg['to_stop'] for leg in legs[:-1]]
    }

def find_routes(source_query, destination_query, departure_time="08:30", preference="recommended"):
    """
    Intelligent multimodal transit router for Ludhiana sample network.
    Finds direct, 1-transfer, and multi-transfer routes between source and destination.
    Returns 4 distinct categorized choices:
      1. fastest
      2. fewest_transfers
      3. lowest_fare
      4. recommended
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    source_stop = get_stop_by_id_or_name(cursor, source_query)
    dest_stop = get_stop_by_id_or_name(cursor, destination_query)

    if not source_stop or not dest_stop:
        conn.close()
        return {
            'success': False,
            'message': 'Source or Destination stop could not be found. Please check spelling or choose from suggested stops.',
            'routes': []
        }

    source_id = source_stop['id']
    dest_id = dest_stop['id']

    if source_id == dest_id:
        conn.close()
        return {
            'success': False,
            'message': 'Source and Destination are the same bus stop! Please choose different locations.',
            'routes': []
        }

    # Fetch all routes and their stops to build graph
    cursor.execute("SELECT id, route_number, route_name FROM bus_routes")
    routes = cursor.fetchall()

    # Map of route_id -> list of stop_ids
    route_stop_map = {}
    for r in routes:
        cursor.execute(
            "SELECT stop_id FROM route_stops WHERE route_id = ? ORDER BY stop_order ASC",
            (r['id'],)
        )
        route_stop_map[r['id']] = [row['stop_id'] for row in cursor.fetchall()]

    candidate_journeys = []

    # 1. Search for DIRECT routes
    for r_id, s_ids in route_stop_map.items():
        if source_id in s_ids and dest_id in s_ids:
            leg = calculate_leg_metrics(cursor, r_id, source_id, dest_id)
            if leg:
                journey = build_route_result([leg], departure_time, cursor)
                candidate_journeys.append(journey)

    # 2. Search for 1-TRANSFER routes
    # Find common interchange stops where Route A (has source) and Route B (has dest) intersect
    source_routes = [r_id for r_id, s_ids in route_stop_map.items() if source_id in s_ids]
    dest_routes = [r_id for r_id, s_ids in route_stop_map.items() if dest_id in s_ids]

    for r1 in source_routes:
        for r2 in dest_routes:
            if r1 == r2:
                continue
            # Common stops between r1 and r2
            interchanges = set(route_stop_map[r1]).intersection(set(route_stop_map[r2]))
            for x_id in interchanges:
                if x_id == source_id or x_id == dest_id:
                    continue
                leg1 = calculate_leg_metrics(cursor, r1, source_id, x_id)
                leg2 = calculate_leg_metrics(cursor, r2, x_id, dest_id)
                if leg1 and leg2:
                    journey = build_route_result([leg1, leg2], departure_time, cursor)
                    candidate_journeys.append(journey)

    # 3. If no routes found yet, search for 2-TRANSFER routes
    if len(candidate_journeys) < 2:
        for r1 in source_routes:
            for x1 in route_stop_map[r1]:
                if x1 == source_id or x1 == dest_id:
                    continue
                # Routes passing through x1
                mid_routes = [r_id for r_id, s_ids in route_stop_map.items() if x1 in s_ids and r_id != r1]
                for r2 in mid_routes:
                    for r3 in dest_routes:
                        if r3 == r1 or r3 == r2:
                            continue
                        interchanges2 = set(route_stop_map[r2]).intersection(set(route_stop_map[r3]))
                        for x2 in interchanges2:
                            if x2 in (source_id, dest_id, x1):
                                continue
                            leg1 = calculate_leg_metrics(cursor, r1, source_id, x1)
                            leg2 = calculate_leg_metrics(cursor, r2, x1, x2)
                            leg3 = calculate_leg_metrics(cursor, r3, x2, dest_id)
                            if leg1 and leg2 and leg3:
                                journey = build_route_result([leg1, leg2, leg3], departure_time, cursor)
                                candidate_journeys.append(journey)

    conn.close()

    if not candidate_journeys:
        return {
            'success': False,
            'message': f"No direct or transfer routes found between '{source_stop['stop_name']}' and '{dest_stop['stop_name']}'.",
            'routes': []
        }

    # Deduplicate candidate journeys based on route sequence summary
    unique_journeys = []
    seen_summaries = set()
    for c in candidate_journeys:
        key = (c['route_summary'], c['num_transfers'], c['total_stops'])
        if key not in seen_summaries:
            seen_summaries.add(key)
            unique_journeys.append(c)

    # Classify options
    # 1. Fastest Route
    fastest = min(unique_journeys, key=lambda j: j['total_duration'])
    
    # 2. Fewest Transfers
    fewest_transfers = min(unique_journeys, key=lambda j: (j['num_transfers'], j['total_duration']))

    # 3. Lowest Fare
    lowest_fare = min(unique_journeys, key=lambda j: (j['total_fare'], j['total_duration']))

    # 4. Recommended Route (balanced: duration + 10*transfers + 0.5*fare)
    recommended = min(unique_journeys, key=lambda j: j['total_duration'] + (j['num_transfers'] * 12) + (j['total_fare'] * 0.4))

    # Mark labels
    results = []

    def attach_option(item, category_key, title, badge_class, reason):
        option = dict(item)
        option['category_key'] = category_key
        option['category_title'] = title
        option['badge_class'] = badge_class
        option['reason'] = reason
        return option

    added_summaries = set()

    # Priority sorting based on requested preference
    rec_opt = attach_option(recommended, 'recommended', 'Recommended Route', 'bg-primary', 'Best balance of travel speed, comfort, and minimal transfers.')
    results.append(rec_opt)
    added_summaries.add(recommended['route_summary'] + f"_{recommended['total_duration']}")

    if (fastest['route_summary'] + f"_{fastest['total_duration']}") not in added_summaries:
        fast_opt = attach_option(fastest, 'fastest', 'Fastest Route', 'bg-success', f'Saves time: estimated ~{fastest["total_duration"]} mins.')
        results.append(fast_opt)
        added_summaries.add(fastest['route_summary'] + f"_{fastest['total_duration']}")

    if (fewest_transfers['route_summary'] + f"_{fewest_transfers['total_duration']}") not in added_summaries:
        few_opt = attach_option(fewest_transfers, 'fewest_transfers', 'Fewest Transfers', 'bg-info text-dark', f'Most convenient: {fewest_transfers["transfer_text"]}.')
        results.append(few_opt)
        added_summaries.add(fewest_transfers['route_summary'] + f"_{fewest_transfers['total_duration']}")

    if (lowest_fare['route_summary'] + f"_{lowest_fare['total_duration']}") not in added_summaries:
        fare_opt = attach_option(lowest_fare, 'lowest_fare', 'Lowest Fare', 'bg-warning text-dark', f'Budget friendly: only Rs. {lowest_fare["total_fare"]}.')
        results.append(fare_opt)
        added_summaries.add(lowest_fare['route_summary'] + f"_{lowest_fare['total_duration']}")

    # If user selected a specific preference, move that category to first place
    if preference == 'fastest':
        results.sort(key=lambda x: 0 if x['category_key'] == 'fastest' else 1)
    elif preference == 'fewest_transfers':
        results.sort(key=lambda x: 0 if x['category_key'] == 'fewest_transfers' else 1)
    elif preference == 'lowest_fare':
        results.sort(key=lambda x: 0 if x['category_key'] == 'lowest_fare' else 1)
    elif preference == 'accessible':
        results.sort(key=lambda x: 0 if x.get('accessible') else 1)

    return {
        'success': True,
        'source': {
            'id': source_stop['id'],
            'name': source_stop['stop_name'],
            'area': source_stop['area'],
            'lat': source_stop['latitude'],
            'lon': source_stop['longitude']
        },
        'destination': {
            'id': dest_stop['id'],
            'name': dest_stop['stop_name'],
            'area': dest_stop['area'],
            'lat': dest_stop['latitude'],
            'lon': dest_stop['longitude']
        },
        'count': len(results),
        'routes': results
    }

if __name__ == '__main__':
    # Test route search
    print("Testing Router...")
    r = find_routes("Railway Station", "PAU")
    print(f"Success: {r['success']}, Count: {r.get('count')}")
    if r['success']:
        for opt in r['routes']:
            print(f"-> {opt['category_title']}: {opt['route_summary']} ({opt['total_duration']} mins, Rs. {opt['total_fare']}, {opt['transfer_text']})")
    
    print("\nTesting Transfer Route (ISBT to Focal Point)...")
    r2 = find_routes("Amar Shaheed Sukhdev ISBT", "Focal Point Phase 5")
    print(f"Success: {r2['success']}, Count: {r2.get('count')}")
    if r2['success']:
        for opt in r2['routes']:
            print(f"-> {opt['category_title']}: {opt['route_summary']} ({opt['total_duration']} mins, Rs. {opt['total_fare']}, {opt['transfer_text']})")
