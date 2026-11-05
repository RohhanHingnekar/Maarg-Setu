import unittest
import json
from app import app
from database import get_db_connection

class MaargSetuTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app
        self.client = self.app.test_client()
        self.client.testing = True

    # 1. Page Views
    def test_page_views(self):
        pages = ['/', '/find-routes', '/nearby-stops', '/explore', '/explore/route/1', '/about', '/login', '/register']
        for p in pages:
            response = self.client.get(p)
            self.assertEqual(response.status_code, 200, f"Page {p} returned {response.status_code}")
            self.assertIn(b'MAARGSETU', response.data, f"MAARGSETU brand missing on {p}")
        print("-> All 8 Page views loaded successfully.")

    # 2. REST API: Stops
    def test_stops_api(self):
        res = self.client.get('/api/stops')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertGreaterEqual(data['count'], 20)

        # Single stop
        res_single = self.client.get('/api/stops/1')
        self.assertEqual(res_single.status_code, 200)
        single_data = res_single.get_json()
        self.assertEqual(single_data['stop']['id'], 1)
        self.assertIn('serving_routes', single_data['stop'])

        # Nearby stops
        res_nearby = self.client.get('/api/stops/nearby?lat=30.9010&lon=75.8450&radius_km=5.0')
        self.assertEqual(res_nearby.status_code, 200)
        nearby_data = res_nearby.get_json()
        self.assertTrue(nearby_data['success'])
        self.assertGreater(nearby_data['count'], 0)
        print("-> Stops and Nearby APIs verified.")

    # 3. REST API: Routes
    def test_routes_api(self):
        res = self.client.get('/api/routes')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertGreaterEqual(data['count'], 7)

        # Single route
        res_r1 = self.client.get('/api/routes/1')
        self.assertEqual(res_r1.status_code, 200)
        r1_data = res_r1.get_json()
        self.assertTrue(r1_data['success'])
        self.assertIn('stops', r1_data['route'])
        self.assertIn('schedules', r1_data['route'])
        print("-> Routes and Route Detail APIs verified.")

    # 4. REST API: Search Routes (Direct & Transfer)
    def test_search_routes_api(self):
        # Direct route test
        res_direct = self.client.post('/api/search-routes', json={
            'source': 'Ludhiana Junction Railway Station',
            'destination': 'Punjab Agricultural University (PAU Gate 2)',
            'departure_time': '08:30',
            'preference': 'recommended'
        })
        self.assertEqual(res_direct.status_code, 200)
        direct_data = res_direct.get_json()
        self.assertTrue(direct_data['success'])
        self.assertGreater(len(direct_data['routes']), 0)
        self.assertEqual(direct_data['routes'][0]['num_transfers'], 0)

        # Transfer route test
        res_transfer = self.client.post('/api/search-routes', json={
            'source': 'Amar Shaheed Sukhdev ISBT (Bus Stand)',
            'destination': 'Focal Point Phase 5',
            'departure_time': '09:00',
            'preference': 'recommended'
        })
        self.assertEqual(res_transfer.status_code, 200)
        transfer_data = res_transfer.get_json()
        self.assertTrue(transfer_data['success'])
        self.assertGreater(len(transfer_data['routes']), 0)
        self.assertGreaterEqual(transfer_data['routes'][0]['num_transfers'], 1)
        print("-> Direct and Transfer Route finding algorithm verified.")

    # 5. User Authentication & Dashboard
    def test_user_auth_and_dashboard(self):
        # Login test user
        res_login = self.client.post('/api/login', json={
            'email': 'commuter@maargsetu.in',
            'password': 'userpassword123'
        })
        self.assertEqual(res_login.status_code, 200)
        self.assertTrue(res_login.get_json()['success'])

        # Check status
        res_status = self.client.get('/api/user/status')
        self.assertTrue(res_status.get_json()['logged_in'])

        # Access Dashboard
        res_dash = self.client.get('/dashboard')
        self.assertEqual(res_dash.status_code, 200)

        # Non-admin cannot access admin portal
        res_admin = self.client.get('/admin')
        self.assertEqual(res_admin.status_code, 302) # Redirects due to flash error
        print("-> User authentication and Role Access Control verified.")

    # 6. Admin Portal & Operations
    def test_admin_operations(self):
        # Login as Admin
        self.client.post('/api/login', json={
            'email': 'admin@maargsetu.in',
            'password': 'adminpassword123'
        })

        # Access Admin Dashboard
        res_admin = self.client.get('/admin')
        self.assertEqual(res_admin.status_code, 200)

        # Admin stats API
        res_stats = self.client.get('/api/admin/stats')
        self.assertEqual(res_stats.status_code, 200)
        stats_data = res_stats.get_json()
        self.assertTrue(stats_data['success'])
        self.assertIn('summary', stats_data)

        # Add a new bus stop
        res_add_stop = self.client.post('/api/admin/stops', json={
            'stop_name': 'Test New Bus Stop',
            'area': 'Civil Lines Test',
            'latitude': 30.9100,
            'longitude': 75.8500,
            'facilities': 'Shelter, Seating'
        })
        self.assertEqual(res_add_stop.status_code, 201)
        new_stop_id = res_add_stop.get_json()['id']

        # Delete the test stop
        res_del_stop = self.client.delete(f'/api/admin/stops/{new_stop_id}')
        self.assertEqual(res_del_stop.status_code, 200)

        # Post an announcement
        res_ann = self.client.post('/api/admin/announcements', json={
            'title': 'Test Service Notice',
            'description': 'Temporary test notice for verification',
            'route_id': None
        })
        self.assertEqual(res_ann.status_code, 201)
        new_ann_id = res_ann.get_json()['id']

        # Delete announcement
        res_del_ann = self.client.delete(f'/api/admin/announcements/{new_ann_id}')
        self.assertEqual(res_del_ann.status_code, 200)

        print("-> Admin portal, stats, and CRUD operations verified.")

if __name__ == '__main__':
    unittest.main()
