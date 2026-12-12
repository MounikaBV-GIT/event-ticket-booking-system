from django.test import TestCase
from .models import Event
from datetime import datetime
from django.utils import timezone

class EventModelTest(TestCase):

    def test_create_event(self):
        event = Event.objects.create(
            event_code="EVT001",
            name="Python Conference",
            venue="Bengaluru",
            category="CONFERENCE",
            date_time=timezone.make_aware(datetime(2027, 1, 15, 10, 0)),
            ticket_price=500.00,
            available_seats=100
        )

        self.assertEqual(event.name, "Python Conference")
        self.assertEqual(event.event_code, "EVT001")
        self.assertEqual(event.available_seats, 100)

    def test_event_code_must_be_unique(self):
        Event.objects.create(
            event_code="EVT001",
            name="Python Conference",
            venue="Bengaluru",
            category="CONFERENCE",
            date_time=timezone.make_aware(datetime(2027, 1, 15, 10, 0)),
            ticket_price=500.00,
            available_seats=100
        )

        with self.assertRaises(Exception):
            Event.objects.create(
                event_code="EVT001",
                name="Django Conference",
                venue="Mysuru",
                category="CONFERENCE",
                date_time=timezone.make_aware(datetime(2027, 2, 15, 10, 0)),
                ticket_price=600.00,
                available_seats=50
            )
    def test_event_string_representation(self):
        event = Event.objects.create(
            event_code="EVT002",
            name="Django Workshop",
            venue="Bengaluru",
            category="CONFERENCE",
            date_time=timezone.make_aware(datetime(2027, 3, 15, 10, 0)),
            ticket_price=300.00,
            available_seats=50
        )

        self.assertEqual(str(event), "Django Workshop")