from rest_framework.test import APITestCase
from django.utils import timezone
from datetime import datetime
from .models import Event
from rest_framework.test import APITestCase
from rest_framework import status
from accounts.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from datetime import timedelta


class EventListAPITest(APITestCase):

    def test_get_all_events(self):
        Event.objects.create(
            event_code="EVT001",
            name="Python Conference",
            venue="Bengaluru",
            category="CONFERENCE",
            date_time=timezone.make_aware(
                datetime(2027, 1, 15, 10, 0)
            ),
            ticket_price=500.00,
            available_seats=100
        )

        response = self.client.get('/api/events/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]['name'],
            'Python Conference'
        )

    def test_search_events_by_name(self):
        Event.objects.create(
            event_code="EVT001",
            name="Python Conference",
            venue="Bengaluru",
            category="CONFERENCE",
            date_time=timezone.make_aware(
                datetime(2027, 1, 15, 10, 0)
            ),
            ticket_price=500.00,
            available_seats=100
        )

        Event.objects.create(
            event_code="EVT002",
            name="Music Festival",
            venue="Mysuru",
            category="CONCERT",
            date_time=timezone.make_aware(
                datetime(2027, 2, 15, 10, 0)
            ),
            ticket_price=800.00,
            available_seats=200
        )

        response = self.client.get(
            '/api/events/?search=Python'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]['name'],
            'Python Conference'
        )

    def test_search_events_is_case_insensitive(self):
        Event.objects.create(
            event_code="EVT003",
            name="Python Conference",
            venue="Bengaluru",
            category="CONFERENCE",
            date_time=timezone.make_aware(
                datetime(2027, 1, 15, 10, 0)
            ),
            ticket_price=500.00,
            available_seats=100
        )

        response = self.client.get(
            '/api/events/?search=python'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]['name'],
            'Python Conference'
        )

    def test_filter_events_by_category(self):
        Event.objects.create(
            event_code="EVT004",
            name="Python Conference",
            venue="Bengaluru",
            category="CONFERENCE",
            date_time=timezone.make_aware(
                datetime(2027, 1, 15, 10, 0)
            ),
            ticket_price=500.00,
            available_seats=100
        )

        Event.objects.create(
            event_code="EVT005",
            name="Music Festival",
            venue="Mysuru",
            category="CONCERT",
            date_time=timezone.make_aware(
                datetime(2027, 2, 15, 10, 0)
            ),
            ticket_price=800.00,
            available_seats=200
        )

        response = self.client.get(
            '/api/events/?category=CONCERT'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]['category'],
            'CONCERT'
        )

    def test_search_and_category_filter_together(self):
        Event.objects.create(
            event_code="EVT006",
            name="Python Conference",
            venue="Bengaluru",
            category="CONFERENCE",
            date_time=timezone.make_aware(
                datetime(2027, 1, 15, 10, 0)
            ),
            ticket_price=500.00,
            available_seats=100
        )

        Event.objects.create(
            event_code="EVT007",
            name="Python Music Festival",
            venue="Mysuru",
            category="CONCERT",
            date_time=timezone.make_aware(
                datetime(2027, 2, 15, 10, 0)
            ),
            ticket_price=800.00,
            available_seats=200
        )

        response = self.client.get(
            '/api/events/?search=Python&category=CONFERENCE'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]['name'],
            'Python Conference'
        )
    def test_anyone_can_view_event_details(self):
        event = Event.objects.create(
            event_code='EVT021',
            name='Django Conference',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.make_aware(
                datetime(2027, 10, 15, 10, 0)
            ),
            ticket_price=500.00,
            available_seats=100
        )

        response = self.client.get(
            f'/api/events/{event.id}/'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['name'], 'Django Conference')

    def test_view_nonexistent_event_returns_404(self):
        response = self.client.get('/api/events/9999/')

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.data['error'],
            'Event not found'
        )
    def test_search_events_by_venue(self):
        Event.objects.create(
            event_code='EVT026',
            name='Python Conference',
            venue='Bengaluru Palace',
            category='CONFERENCE',
            date_time=timezone.make_aware(
                datetime(2027, 10, 15, 10, 0)
            ),
            ticket_price=500.00,
            available_seats=100
        )

        response = self.client.get(
            '/api/events/?search=Bengaluru'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]['venue'],
            'Bengaluru Palace'
        )
    def test_search_venue_is_case_insensitive(self):
        Event.objects.create(
            event_code='EVT027',
            name='Python Conference',
            venue='Bengaluru Palace',
            category='CONFERENCE',
            date_time=timezone.make_aware(
                datetime(2027, 10, 15, 10, 0)
            ),
            ticket_price=500.00,
            available_seats=100
        )

        response = self.client.get(
            '/api/events/?search=bengaluru'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
    def test_search_returns_empty_list_when_no_event_matches(self):
        response = self.client.get(
            '/api/events/?search=NonExistingEvent'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, [])
    def test_filter_events_by_invalid_category(self):
        response = self.client.get(
            '/api/events/?category=INVALID')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, [])
    def test_category_filter_excludes_other_categories(self):
        Event.objects.create(
            event_code='EVT028',
            name='Python Conference',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.make_aware(
                datetime(2027, 10, 15, 10, 0)
            ),
            ticket_price=500.00,
            available_seats=100
        )

        Event.objects.create(
            event_code='EVT029',
            name='Rock Concert',
            venue='Mysuru',
            category='CONCERT',
            date_time=timezone.make_aware(
                datetime(2027, 11, 15, 10, 0)
            ),
            ticket_price=800.00,
            available_seats=200
        )

        response = self.client.get(
            '/api/events/?category=CONFERENCE'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]['category'],
            'CONFERENCE'
        )
    def test_filter_events_by_date_range(self):
        Event.objects.create(
            event_code='DATE001',
            name='January Event',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.now() + timedelta(days=5),
            ticket_price=500,
            available_seats=50
        )

        Event.objects.create(
            event_code='DATE002',
            name='February Event',
            venue='Mysuru',
            category='CONFERENCE',
            date_time=timezone.now() + timedelta(days=20),
            ticket_price=700,
            available_seats=50
        )

        start_date = (timezone.now() + timedelta(days=3)).date()
        end_date = (timezone.now() + timedelta(days=10)).date()

        response = self.client.get(
            f'/api/events/?start_date={start_date}&end_date={end_date}'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['event_code'], 'DATE001')
    def test_filter_events_by_price_range(self):
        Event.objects.create(
            event_code='PRICE001',
            name='Affordable Event',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.now() + timedelta(days=5),
            ticket_price=500,
            available_seats=50
        )

        Event.objects.create(
            event_code='PRICE002',
            name='Premium Event',
            venue='Mysuru',
            category='CONFERENCE',
            date_time=timezone.now() + timedelta(days=10),
            ticket_price=2000,
            available_seats=50
        )

        response = self.client.get(
            '/api/events/?min_price=400&max_price=1000'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['event_code'], 'PRICE001')
        
class EventCreationPermissionTest(APITestCase):

    def test_customer_cannot_create_event(self):
        response = self.client.post(
            '/api/events/',
            {
                'event_code': 'EVT008',
                'name': 'Python Conference',
                'venue': 'Bengaluru',
                'category': 'CONFERENCE',
                'date_time': '2027-05-15T10:00:00Z',
                'ticket_price': '500.00',
                'available_seats': 100
            },
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )
    def test_authenticated_customer_cannot_create_event(self):
        customer = User.objects.create_user(
            username='customer1',
            password='testpass123',
            role='CUSTOMER'
        )

        self.client.force_authenticate(user=customer)

        response = self.client.post(
            '/api/events/',
            {
                'event_code': 'EVT009',
                'name': 'Python Conference',
                'venue': 'Bengaluru',
                'category': 'CONFERENCE',
                'date_time': '2027-05-15T10:00:00Z',
                'ticket_price': '500.00',
                'available_seats': 100
            },
            format='json'
        )

        self.assertEqual(response.status_code, 403)

    def test_admin_can_create_event(self):
        admin = User.objects.create_user(
            username='admin1',
            password='adminpass123',
            role='ADMIN',
            is_staff=True
        )

        self.client.force_authenticate(user=admin)

        response = self.client.post(
            '/api/events/',
            {
                'event_code': 'EVT010',
                'name': 'Django Developer Conference',
                'venue': 'Bengaluru',
                'category': 'CONFERENCE',
                'date_time': '2027-06-15T10:00:00Z',
                'ticket_price': '750.00',
                'available_seats': 150
            },
            format='json'
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            response.data['name'],
            'Django Developer Conference'
        )
    def test_admin_cannot_create_duplicate_event_code(self):
        admin = User.objects.create_user(
            username='admin2',
            password='adminpass123',
            role='ADMIN',
            is_staff=True
        )

        self.client.force_authenticate(user=admin)

        event_data = {
            'event_code': 'EVT011',
            'name': 'Python Conference',
            'venue': 'Bengaluru',
            'category': 'CONFERENCE',
            'date_time': '2027-06-15T10:00:00Z',
            'ticket_price': '750.00',
            'available_seats': 150
        }

        first_response = self.client.post(
            '/api/events/', event_data, format='json'
        )

        second_response = self.client.post(
            '/api/events/', event_data, format='json'
        )

        self.assertEqual(first_response.status_code, 201)
        self.assertEqual(second_response.status_code, 400)
    def test_admin_cannot_create_event_with_invalid_category(self):
        admin = User.objects.create_user(
            username='admin3',
            password='adminpass123',
            role='ADMIN',
            is_staff=True
        )

        self.client.force_authenticate(user=admin)

        response = self.client.post(
            '/api/events/',
            {
                'event_code': 'EVT012',
                'name': 'Invalid Category Event',
                'venue': 'Bengaluru',
                'category': 'EXHIBITION',
                'date_time': '2027-07-15T10:00:00Z',
                'ticket_price': '500.00',
                'available_seats': 100
            },
            format='json'
        )

        self.assertEqual(response.status_code, 400)
    def test_admin_cannot_create_event_with_negative_price(self):
        admin = User.objects.create_user(
            username='admin4',
            password='adminpass123',
            role='ADMIN',
            is_staff=True
        )

        self.client.force_authenticate(user=admin)

        response = self.client.post(
            '/api/events/',
            {
                'event_code': 'EVT013',
                'name': 'Python Conference',
                'venue': 'Bengaluru',
                'category': 'CONFERENCE',
                'date_time': '2027-07-15T10:00:00Z',
                'ticket_price': '-500.00',
                'available_seats': 100
            },
            format='json'
        )

        self.assertEqual(response.status_code, 400)

    def test_admin_can_create_event_with_zero_price(self):
        admin = User.objects.create_user(
            username='admin5',
            password='adminpass123',
            role='ADMIN',
            is_staff=True
        )

        self.client.force_authenticate(user=admin)

        response = self.client.post(
            '/api/events/',
            {
                'event_code': 'EVT014',
                'name': 'Free Python Workshop',
                'venue': 'Bengaluru',
                'category': 'CONFERENCE',
                'date_time': '2027-08-15T10:00:00Z',
                'ticket_price': '0.00',
                'available_seats': 100
            },
            format='json'
        )

        self.assertEqual(response.status_code, 201)
    def test_admin_cannot_create_event_with_negative_seats(self):
        admin = User.objects.create_user(
            username='admin6',
            password='adminpass123',
            role='ADMIN',
            is_staff=True
        )

        self.client.force_authenticate(user=admin)

        response = self.client.post(
            '/api/events/',
            {
                'event_code': 'EVT015',
                'name': 'Python Workshop',
                'venue': 'Bengaluru',
                'category': 'CONFERENCE',
                'date_time': '2027-09-15T10:00:00Z',
                'ticket_price': '500.00',
                'available_seats': -10
            },
            format='json'
        )

        self.assertEqual(response.status_code, 400)

    def test_admin_cannot_create_event_in_the_past(self):
        admin = User.objects.create_user(
            username='admin7',
            password='adminpass123',
            role='ADMIN',
            is_staff=True
        )

        self.client.force_authenticate(user=admin)

        response = self.client.post(
            '/api/events/',
            {
                'event_code': 'EVT016',
                'name': 'Old Python Conference',
                'venue': 'Bengaluru',
                'category': 'CONFERENCE',
                'date_time': '2020-01-15T10:00:00Z',
                'ticket_price': '500.00',
                'available_seats': 100
            },
            format='json'
        )

        self.assertEqual(response.status_code, 400)

    def test_customer_cannot_update_event(self):
        customer = User.objects.create_user(
            username='customer2',
            password='testpass123',
            role='CUSTOMER'
        )

        event = Event.objects.create(
            event_code='EVT017',
            name='Python Conference',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.make_aware(
                datetime(2027, 10, 15, 10, 0)
            ),
            ticket_price=500.00,
            available_seats=100
        )

        self.client.force_authenticate(user=customer)

        response = self.client.patch(
            f'/api/events/{event.id}/',
            {'name': 'Updated Python Conference'},
            format='json'
        )

        self.assertEqual(response.status_code, 403)
    def test_admin_can_update_event(self):
        admin = User.objects.create_user(
            username='admin8',
            password='adminpass123',
            role='ADMIN',
            is_staff=True
        )

        event = Event.objects.create(
            event_code='EVT018',
            name='Python Conference',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.make_aware(
                datetime(2027, 10, 15, 10, 0)
            ),
            ticket_price=500.00,
            available_seats=100
        )

        self.client.force_authenticate(user=admin)

        response = self.client.patch(
            f'/api/events/{event.id}/',
            {'name': 'Advanced Python Conference'},
            format='json'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data['name'],
            'Advanced Python Conference'
        )
    def test_customer_cannot_delete_event(self):
        customer = User.objects.create_user(
            username='customer3',
            password='testpass123',
            role='CUSTOMER'
        )

        event = Event.objects.create(
            event_code='EVT019',
            name='Python Conference',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.make_aware(
                datetime(2027, 10, 15, 10, 0)
            ),
            ticket_price=500.00,
            available_seats=100
        )

        self.client.force_authenticate(user=customer)

        response = self.client.delete(
            f'/api/events/{event.id}/'
        )

        self.assertEqual(response.status_code, 403)

        self.assertTrue(
            Event.objects.filter(id=event.id).exists()
        )
    def test_admin_can_delete_event(self):
        admin = User.objects.create_user(
            username='admin2',
            password='testpass123',
            role='ADMIN',
            is_staff=True
        )

        event = Event.objects.create(
            event_code='EVT020',
            name='Python Conference',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.make_aware(
                datetime(2027, 10, 15, 10, 0)
            ),
            ticket_price=500.00,
            available_seats=100
        )

        self.client.force_authenticate(user=admin)

        response = self.client.delete(
            f'/api/events/{event.id}/'
        )

        self.assertEqual(response.status_code, 204)

        self.assertFalse(
            Event.objects.filter(id=event.id).exists()
        )

    def test_admin_cannot_delete_nonexistent_event(self):
        admin = User.objects.create_user(
            username='admin3',
            password='testpass123',
            role='ADMIN',
            is_staff=True
        )

        self.client.force_authenticate(user=admin)

        response = self.client.delete('/api/events/9999/')

        self.assertEqual(response.status_code, 404)

    def test_customer_cannot_replace_event(self):
        customer = User.objects.create_user(
            username='customer4',
            password='testpass123',
            role='CUSTOMER'
        )

        event = Event.objects.create(
            event_code='EVT022',
            name='Python Conference',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.make_aware(
                datetime(2027, 10, 15, 10, 0)
            ),
            ticket_price=500.00,
            available_seats=100
        )

        self.client.force_authenticate(user=customer)

        response = self.client.put(
            f'/api/events/{event.id}/',
            {
                'event_code': 'EVT022',
                'name': 'Updated Conference',
                'venue': 'Mysuru',
                'category': 'CONFERENCE',
                'date_time': '2027-10-15T10:00:00+05:30',
                'ticket_price': 600.00,
                'available_seats': 80
            },
            format='json'
        )

        self.assertEqual(response.status_code, 403)
        event.refresh_from_db()
        self.assertEqual(event.name, 'Python Conference')

    def test_admin_can_replace_event(self):
        admin = User.objects.create_user(
            username='admin4',
            password='testpass123',
            role='ADMIN',
            is_staff=True
        )

        event = Event.objects.create(
            event_code='EVT023',
            name='Python Conference',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.make_aware(
                datetime(2027, 10, 15, 10, 0)
            ),
            ticket_price=500.00,
            available_seats=100
        )

        self.client.force_authenticate(user=admin)

        response = self.client.put(
            f'/api/events/{event.id}/',
            {
                'event_code': 'EVT023',
                'name': 'Updated Python Conference',
                'venue': 'Mysuru',
                'category': 'CONFERENCE',
                'date_time': '2027-10-15T10:00:00+05:30',
                'ticket_price': 600.00,
                'available_seats': 80
            },
            format='json'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data['name'],
            'Updated Python Conference'
        )
    def test_unauthenticated_user_cannot_update_event(self):
        event = Event.objects.create(
            event_code='EVT024',
            name='Python Conference',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.make_aware(
                datetime(2027, 10, 15, 10, 0)
            ),
            ticket_price=500.00,
            available_seats=100
        )

        response = self.client.patch(
            f'/api/events/{event.id}/',
            {'name': 'Updated Conference'},
            format='json'
        )

        self.assertEqual(response.status_code, 401)
    def test_unauthenticated_user_cannot_delete_event(self):
        event = Event.objects.create(
            event_code='EVT025',
            name='Python Conference',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.make_aware(
                datetime(2027, 10, 15, 10, 0)
            ),
            ticket_price=500.00,
            available_seats=100
        )

        response = self.client.delete(
            f'/api/events/{event.id}/'
        )

        self.assertEqual(response.status_code, 401)

        self.assertTrue(
            Event.objects.filter(id=event.id).exists()
        )
    def test_customer_with_jwt_cannot_create_event(self):
        user = User.objects.create_user(
            username='jwtcustomer',
            password='StrongPass123!',
            role='CUSTOMER'
        )

        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)

        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {access_token}'
        )

        response = self.client.post('/api/events/', {
            'event_code': 'JWT001',
            'name': 'JWT Test Event',
            'venue': 'Bengaluru',
            'category': 'CONCERT',
            'date_time': timezone.now() + timedelta(days=10),
            'ticket_price': '500.00',
            'available_seats': 100
        }, format='json')

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    def test_admin_with_jwt_can_create_event(self):
        admin = User.objects.create_user(
            username='jwtadmin',
            password='StrongPass123!',
            role='ADMIN',
            is_staff=True
        )

        refresh = RefreshToken.for_user(admin)
        access_token = str(refresh.access_token)

        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {access_token}'
        )

        response = self.client.post('/api/events/', {
            'event_code': 'JWT002',
            'name': 'Admin JWT Event',
            'venue': 'Bengaluru',
            'category': 'CONCERT',
            'date_time': timezone.now() + timedelta(days=10),
            'ticket_price': '500.00',
            'available_seats': 100
        }, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Event.objects.count(), 1)