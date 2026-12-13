from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
from events.models import Event
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Booking
User = get_user_model()


class BookingAPITest(APITestCase):

    def test_unauthenticated_user_cannot_create_booking(self):
        event = Event.objects.create(
            event_code='API001',
            name='Python Conference',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.now() + timedelta(days=10),
            ticket_price=Decimal('500.00'),
            available_seats=50
        )

        response = self.client.post('/api/bookings/', {
            'event': event.id,
            'ticket_count': 2
        }, format='json')

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )
    def test_customer_can_create_booking(self):
        user = User.objects.create_user(
            username='bookingcustomer',
            password='StrongPass123!'
        )

        refresh = RefreshToken.for_user(user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {str(refresh.access_token)}'
        )

        event = Event.objects.create(
            event_code='API002',
            name='Django Conference',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.now() + timedelta(days=15),
            ticket_price=Decimal('500.00'),
            available_seats=50
        )

        response = self.client.post('/api/bookings/', {
            'event': event.id,
            'ticket_count': 2
        }, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        booking = Booking.objects.get(user=user, event=event)

        self.assertEqual(booking.ticket_count, 2)
        self.assertEqual(booking.total_price, Decimal('1000.00'))

        event.refresh_from_db()
        self.assertEqual(event.available_seats, 48)
    def test_customer_cannot_book_more_than_available_seats(self):
        user = User.objects.create_user(
            username='overbookcustomer',
            password='StrongPass123!'
        )

        refresh = RefreshToken.for_user(user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {str(refresh.access_token)}'
        )

        event = Event.objects.create(
            event_code='API003',
            name='Sold Out Conference',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.now() + timedelta(days=20),
            ticket_price=Decimal('500.00'),
            available_seats=3
        )

        response = self.client.post('/api/bookings/', {
            'event': event.id,
            'ticket_count': 5
        }, format='json')

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        event.refresh_from_db()
        self.assertEqual(event.available_seats, 3)

        self.assertEqual(Booking.objects.filter(event=event).count(), 0)
    def test_customer_cannot_book_zero_tickets(self):
        user = User.objects.create_user(
            username='zeroticketcustomer',
            password='StrongPass123!'
        )

        refresh = RefreshToken.for_user(user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {str(refresh.access_token)}'
        )

        event = Event.objects.create(
            event_code='API004',
            name='Python Workshop',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.now() + timedelta(days=25),
            ticket_price=Decimal('500.00'),
            available_seats=20
        )

        response = self.client.post('/api/bookings/', {
            'event': event.id,
            'ticket_count': 0
        }, format='json')

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertEqual(Booking.objects.count(), 0)
    def test_customer_cannot_book_past_event(self):
        user = User.objects.create_user(
            username='pastcustomer',
            password='StrongPass123!'
        )

        refresh = RefreshToken.for_user(user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {str(refresh.access_token)}'
        )

        event = Event.objects.create(
            event_code='API005',
            name='Past Conference',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.now() - timedelta(days=1),
            ticket_price=Decimal('500.00'),
            available_seats=20
        )

        response = self.client.post('/api/bookings/', {
            'event': event.id,
            'ticket_count': 2
        }, format='json')

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertEqual(Booking.objects.count(), 0)

        event.refresh_from_db()
        self.assertEqual(event.available_seats, 20)
    def test_customer_cannot_book_nonexistent_event(self):
        user = User.objects.create_user(
            username='invalid_event_customer',
            password='StrongPass123!'
        )

        refresh = RefreshToken.for_user(user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {str(refresh.access_token)}'
        )

        response = self.client.post('/api/bookings/', {
            'event': 99999,
            'ticket_count': 2
        }, format='json')

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

        self.assertEqual(Booking.objects.count(), 0)
    def test_customer_cannot_book_with_invalid_ticket_count(self):
        user = User.objects.create_user(
            username='invalid_ticket_customer',
            password='StrongPass123!'
        )

        refresh = RefreshToken.for_user(user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {str(refresh.access_token)}'
        )

        event = Event.objects.create(
            event_code='API006',
            name='Python Workshop',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.now() + timedelta(days=30),
            ticket_price=Decimal('500.00'),
            available_seats=20
        )

        response = self.client.post('/api/bookings/', {
            'event': event.id,
            'ticket_count': 'abc'
        }, format='json')

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertEqual(Booking.objects.count(), 0)
    def test_customer_cannot_book_without_ticket_count(self):
        user = User.objects.create_user(
            username='missing_ticket_customer',
            password='StrongPass123!'
        )

        refresh = RefreshToken.for_user(user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {str(refresh.access_token)}'
        )

        event = Event.objects.create(
            event_code='API007',
            name='Django Workshop',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.now() + timedelta(days=35),
            ticket_price=Decimal('400.00'),
            available_seats=20
        )

        response = self.client.post('/api/bookings/', {
            'event': event.id
        }, format='json')

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertEqual(Booking.objects.count(), 0)
    def test_customer_can_book_exact_available_seats(self):
        user = User.objects.create_user(
            username='exact_seats_customer',
            password='StrongPass123!'
        )

        refresh = RefreshToken.for_user(user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {str(refresh.access_token)}'
        )

        event = Event.objects.create(
            event_code='API008',
            name='Python Summit',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.now() + timedelta(days=40),
            ticket_price=Decimal('500.00'),
            available_seats=5
        )

        response = self.client.post('/api/bookings/', {
            'event': event.id,
            'ticket_count': 5
        }, format='json')

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        event.refresh_from_db()
        self.assertEqual(event.available_seats, 0)

        booking = Booking.objects.get(user=user, event=event)
        self.assertEqual(booking.total_price, Decimal('2500.00'))
    def test_customer_can_cancel_own_booking(self):
        user = User.objects.create_user(
            username='cancel_customer',
            password='StrongPass123!'
        )

        refresh = RefreshToken.for_user(user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {str(refresh.access_token)}'
        )

        event = Event.objects.create(
            event_code='API009',
            name='Cancellation Test Event',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.now() + timedelta(days=45),
            ticket_price=Decimal('500.00'),
            available_seats=50
        )

        booking = Booking.objects.create(
            user=user,
            event=event,
            ticket_count=2,
            total_price=Decimal('1000.00')
        )

        event.available_seats = 48
        event.save()

        response = self.client.post(
            f'/api/bookings/{booking.id}/cancel/'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        booking.refresh_from_db()
        event.refresh_from_db()

        self.assertEqual(booking.status, Booking.Status.CANCELLED)
        self.assertEqual(event.available_seats, 50)
    def test_customer_cannot_cancel_another_users_booking(self):
        owner = User.objects.create_user(
            username='owner',
            password='TestPass123!'
        )
        other_user = User.objects.create_user(
            username='other',
            password='TestPass123!'
        )

        event = Event.objects.create(
            event_code='OWNER01',
            name='Ownership Test Event',
            venue='Bengaluru',
            category='CONCERT',
            date_time=timezone.now() + timedelta(days=5),
            ticket_price=Decimal('500.00'),
            available_seats=48
        )

        booking = Booking.objects.create(
            user=owner,
            event=event,
            ticket_count=2,
            total_price=Decimal('1000.00')
        )

        token = RefreshToken.for_user(other_user).access_token
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )

        response = self.client.post(
            f'/api/bookings/{booking.id}/cancel/'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        booking.refresh_from_db()
        event.refresh_from_db()

        self.assertEqual(booking.status, Booking.Status.CONFIRMED)
        self.assertEqual(event.available_seats, 48)
    def test_customer_cannot_cancel_already_cancelled_booking(self):
        user = User.objects.create_user(
            username='canceluser',
            password='TestPass123!'
        )

        event = Event.objects.create(
            event_code='CANCEL01',
            name='Cancellation Test Event',
            venue='Bengaluru',
            category='CONCERT',
            date_time=timezone.now() + timedelta(days=5),
            ticket_price=Decimal('500.00'),
            available_seats=50
        )

        booking = Booking.objects.create(
            user=user,
            event=event,
            ticket_count=2,
            total_price=Decimal('1000.00'),
            status=Booking.Status.CANCELLED
        )

        token = RefreshToken.for_user(user).access_token
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )

        response = self.client.post(
            f'/api/bookings/{booking.id}/cancel/'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        booking.refresh_from_db()
        event.refresh_from_db()

        self.assertEqual(booking.status, Booking.Status.CANCELLED)
        self.assertEqual(event.available_seats, 50)
    def test_customer_cannot_cancel_after_event_started(self):
        user = User.objects.create_user(
            username='pastcanceluser',
            password='TestPass123!'
        )

        event = Event.objects.create(
            event_code='PASTCAN01',
            name='Past Event',
            venue='Bengaluru',
            category='CONCERT',
            date_time=timezone.now() - timedelta(days=1),
            ticket_price=Decimal('500.00'),
            available_seats=48
        )

        booking = Booking.objects.create(
            user=user,
            event=event,
            ticket_count=2,
            total_price=Decimal('1000.00')
        )

        token = RefreshToken.for_user(user).access_token
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )

        response = self.client.post(
            f'/api/bookings/{booking.id}/cancel/'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        booking.refresh_from_db()
        event.refresh_from_db()

        self.assertEqual(booking.status, Booking.Status.CONFIRMED)
        self.assertEqual(event.available_seats, 48)
    def test_unauthenticated_user_cannot_cancel_booking(self):
        user = User.objects.create_user(
            username='authcanceluser',
            password='TestPass123!'
        )

        event = Event.objects.create(
            event_code='AUTHCAN01',
            name='Authentication Test Event',
            venue='Bengaluru',
            category='CONCERT',
            date_time=timezone.now() + timedelta(days=5),
            ticket_price=Decimal('500.00'),
            available_seats=48
        )

        booking = Booking.objects.create(
            user=user,
            event=event,
            ticket_count=2,
            total_price=Decimal('1000.00')
        )

        response = self.client.post(
            f'/api/bookings/{booking.id}/cancel/'
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

        booking.refresh_from_db()
        event.refresh_from_db()

        self.assertEqual(booking.status, Booking.Status.CONFIRMED)
        self.assertEqual(event.available_seats, 48)
    def test_customer_cannot_cancel_nonexistent_booking(self):
        user = User.objects.create_user(
            username='missingbookinguser',
            password='TestPass123!'
        )

        token = RefreshToken.for_user(user).access_token
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )

        response = self.client.post('/api/bookings/99999/cancel/')

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    def test_customer_can_view_only_own_bookings(self):
        user = User.objects.create_user(
            username='historyuser',
            password='TestPass123!'
        )
        other_user = User.objects.create_user(
            username='otherhistoryuser',
            password='TestPass123!'
        )

        event = Event.objects.create(
            event_code='HISTORY01',
            name='Booking History Event',
            venue='Bengaluru',
            category='CONCERT',
            date_time=timezone.now() + timedelta(days=5),
            ticket_price=Decimal('500.00'),
            available_seats=46
        )

        own_booking = Booking.objects.create(
            user=user,
            event=event,
            ticket_count=2,
            total_price=Decimal('1000.00')
        )

        Booking.objects.create(
            user=other_user,
            event=event,
            ticket_count=2,
            total_price=Decimal('1000.00')
        )

        token = RefreshToken.for_user(user).access_token
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )

        response = self.client.get('/api/bookings/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['id'], own_booking.id)
    def test_unauthenticated_user_cannot_view_bookings(self):
        response = self.client.get('/api/bookings/')

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )
    def test_booking_history_returns_event_and_booking_details(self):
        user = User.objects.create_user(
            username='detailsuser',
            password='TestPass123!'
        )

        event = Event.objects.create(
            event_code='DETAILS01',
            name='Python Conference',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.now() + timedelta(days=5),
            ticket_price=Decimal('500.00'),
            available_seats=48
        )

        booking = Booking.objects.create(
            user=user,
            event=event,
            ticket_count=2,
            total_price=Decimal('1000.00')
        )

        token = RefreshToken.for_user(user).access_token
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )

        response = self.client.get('/api/bookings/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]['event_name'], 'Python Conference')
        self.assertEqual(response.data[0]['ticket_count'], 2)
        self.assertEqual(response.data[0]['total_price'], '1000.00')
        self.assertEqual(response.data[0]['status'], 'CONFIRMED')
    def test_booking_history_includes_cancelled_bookings(self):
        user = User.objects.create_user(
            username='cancelhistoryuser',
            password='TestPass123!'
        )

        event = Event.objects.create(
            event_code='CANHIST01',
            name='Cancelled History Event',
            venue='Bengaluru',
            category='CONCERT',
            date_time=timezone.now() + timedelta(days=5),
            ticket_price=Decimal('500.00'),
            available_seats=50
        )

        booking = Booking.objects.create(
            user=user,
            event=event,
            ticket_count=2,
            total_price=Decimal('1000.00'),
            status=Booking.Status.CANCELLED
        )

        token = RefreshToken.for_user(user).access_token
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )

        response = self.client.get('/api/bookings/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['id'], booking.id)
        self.assertEqual(response.data[0]['status'], 'CANCELLED')
    def test_booking_history_shows_newest_booking_first(self):
        user = User.objects.create_user(
            username='orderuser',
            password='TestPass123!'
        )

        event1 = Event.objects.create(
            event_code='ORDER01',
            name='First Event',
            venue='Bengaluru',
            category='CONCERT',
            date_time=timezone.now() + timedelta(days=5),
            ticket_price=Decimal('500.00'),
            available_seats=50
        )

        event2 = Event.objects.create(
            event_code='ORDER02',
            name='Second Event',
            venue='Bengaluru',
            category='CONCERT',
            date_time=timezone.now() + timedelta(days=6),
            ticket_price=Decimal('600.00'),
            available_seats=50
        )

        first_booking = Booking.objects.create(
            user=user,
            event=event1,
            ticket_count=1,
            total_price=Decimal('500.00'),
            booked_at=timezone.now() - timedelta(days=1)
        )

        second_booking = Booking.objects.create(
            user=user,
            event=event2,
            ticket_count=1,
            total_price=Decimal('600.00'),
            booked_at=timezone.now()
        )

        token = RefreshToken.for_user(user).access_token
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )

        response = self.client.get('/api/bookings/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
        self.assertEqual(response.data[0]['id'], second_booking.id)
        self.assertEqual(response.data[1]['id'], first_booking.id)
    def test_customer_can_access_booking_history_me_endpoint(self):
        user = User.objects.create_user(
            username='meendpointuser',
            password='TestPass123!'
        )
        self.client.force_authenticate(user=user)

        response = self.client.get('/api/bookings/me/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, [])