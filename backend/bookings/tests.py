from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
from events.models import Event
from .models import Booking

User = get_user_model()


class BookingModelTest(TestCase):

    def test_create_booking(self):
        user = User.objects.create_user(
            username='customer1',
            password='StrongPass123!'
        )

        event = Event.objects.create(
            event_code='BOOK001',
            name='Python Conference',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.now() + timedelta(days=10),
            ticket_price=Decimal('500.00'),
            available_seats=100
        )

        booking = Booking.objects.create(
            user=user,
            event=event,
            ticket_count=2,
            total_price=Decimal('1000.00')
        )

        self.assertEqual(booking.user, user)
        self.assertEqual(booking.event, event)
        self.assertEqual(booking.ticket_count, 2)
        self.assertEqual(booking.total_price, Decimal('1000.00'))
        self.assertEqual(booking.status, 'CONFIRMED')
    def test_booking_price_remains_unchanged_when_event_price_changes(self):
        user = User.objects.create_user(
            username='customer2',
            password='StrongPass123!'
        )

        event = Event.objects.create(
            event_code='BOOK002',
            name='Django Workshop',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.now() + timedelta(days=15),
            ticket_price=Decimal('500.00'),
            available_seats=50
        )

        booking = Booking.objects.create(
            user=user,
            event=event,
            ticket_count=2,
            total_price=Decimal('1000.00')
        )

        event.ticket_price = Decimal('800.00')
        event.save()

        booking.refresh_from_db()

        self.assertEqual(booking.total_price, Decimal('1000.00'))
        self.assertEqual(event.ticket_price, Decimal('800.00'))
    def test_new_booking_has_confirmed_status_by_default(self):
        user = User.objects.create_user(
            username='customer3',
            password='StrongPass123!'
        )

        event = Event.objects.create(
            event_code='BOOK003',
            name='Python Workshop',
            venue='Mysuru',
            category='CONFERENCE',
            date_time=timezone.now() + timedelta(days=20),
            ticket_price=Decimal('300.00'),
            available_seats=40
        )

        booking = Booking.objects.create(
            user=user,
            event=event,
            ticket_count=1,
            total_price=Decimal('300.00')
        )

        self.assertEqual(booking.status, Booking.Status.CONFIRMED)
    def test_booking_string_representation(self):
        user = User.objects.create_user(
            username='customer4',
            password='StrongPass123!'
        )

        event = Event.objects.create(
            event_code='BOOK004',
            name='Django Conference',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.now() + timedelta(days=25),
            ticket_price=Decimal('400.00'),
            available_seats=30
        )

        booking = Booking.objects.create(
            user=user,
            event=event,
            ticket_count=2,
            total_price=Decimal('800.00')
        )

        self.assertEqual(
            str(booking),
            f"Booking {booking.id} - customer4"
        )
    def test_booking_must_have_at_least_one_ticket(self):
        user = User.objects.create_user(
            username='customer5',
            password='StrongPass123!'
        )

        event = Event.objects.create(
            event_code='BOOK005',
            name='Tech Conference',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.now() + timedelta(days=30),
            ticket_price=Decimal('500.00'),
            available_seats=50
        )

        booking = Booking(
            user=user,
            event=event,
            ticket_count=0,
            total_price=Decimal('0.00')
        )

        with self.assertRaises(Exception):
            booking.full_clean()
    def test_booking_cannot_have_negative_ticket_count(self):
        user = User.objects.create_user(
            username='customer6',
            password='StrongPass123!'
        )

        event = Event.objects.create(
            event_code='BOOK006',
            name='Python Summit',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.now() + timedelta(days=35),
            ticket_price=Decimal('500.00'),
            available_seats=50
        )

        booking = Booking(
            user=user,
            event=event,
            ticket_count=-2,
            total_price=Decimal('-1000.00')
        )

        with self.assertRaises(Exception):
            booking.full_clean()
    def test_booking_cannot_have_negative_total_price(self):
        user = User.objects.create_user(
            username='customer7',
            password='StrongPass123!'
        )

        event = Event.objects.create(
            event_code='BOOK007',
            name='Developer Conference',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.now() + timedelta(days=40),
            ticket_price=Decimal('500.00'),
            available_seats=50
        )

        booking = Booking(
            user=user,
            event=event,
            ticket_count=1,
            total_price=Decimal('-500.00')
        )

        with self.assertRaises(Exception):
            booking.full_clean()
    def test_booking_records_creation_time(self):
        user = User.objects.create_user(
            username='customer8',
            password='StrongPass123!'
        )

        event = Event.objects.create(
            event_code='BOOK008',
            name='Django Summit',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.now() + timedelta(days=45),
            ticket_price=Decimal('500.00'),
            available_seats=50
        )

        before_booking = timezone.now()

        booking = Booking.objects.create(
            user=user,
            event=event,
            ticket_count=1,
            total_price=Decimal('500.00')
        )

        after_booking = timezone.now()

        self.assertGreaterEqual(booking.booked_at, before_booking)
        self.assertLessEqual(booking.booked_at, after_booking)
    def test_booking_cannot_be_created_for_past_event(self):
        user = User.objects.create_user(
            username='customer9',
            password='StrongPass123!'
        )

        event = Event.objects.create(
            event_code='BOOK009',
            name='Past Python Conference',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.now() - timedelta(days=1),
            ticket_price=Decimal('500.00'),
            available_seats=50
        )

        booking = Booking(
            user=user,
            event=event,
            ticket_count=1,
            total_price=Decimal('500.00')
        )

        with self.assertRaises(Exception):
            booking.full_clean()
    def test_booking_cannot_exceed_available_seats(self):
        user = User.objects.create_user(
            username='customer10',
            password='StrongPass123!'
        )

        event = Event.objects.create(
            event_code='BOOK010',
            name='Tech Summit',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.now() + timedelta(days=50),
            ticket_price=Decimal('500.00'),
            available_seats=5
        )

        booking = Booking(
            user=user,
            event=event,
            ticket_count=6,
            total_price=Decimal('3000.00')
        )

        with self.assertRaises(Exception):
            booking.full_clean()
    def test_booking_rejected_when_no_seats_available(self):
        user = User.objects.create_user(
            username='customer11',
            password='StrongPass123!'
        )

        event = Event.objects.create(
            event_code='BOOK011',
            name='Sold Out Conference',
            venue='Bengaluru',
            category='CONFERENCE',
            date_time=timezone.now() + timedelta(days=55),
            ticket_price=Decimal('500.00'),
            available_seats=0
        )

        booking = Booking(
            user=user,
            event=event,
            ticket_count=1,
            total_price=Decimal('500.00')
        )

        with self.assertRaises(Exception):
            booking.full_clean()