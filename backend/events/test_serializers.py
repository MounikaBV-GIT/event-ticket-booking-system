from django.test import TestCase
from .models import Event
from .serializers import EventSerializer


class EventSerializerTest(TestCase):

    def test_event_serializer_contains_expected_fields(self):
        serializer = EventSerializer()

        expected_fields = {
            'id',
            'event_code',
            'name',
            'venue',
            'category',
            'date_time',
            'ticket_price',
            'available_seats'
        }

        self.assertEqual(
            set(serializer.fields.keys()),
            expected_fields
        )