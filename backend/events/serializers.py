from rest_framework import serializers
from .models import Event
from django.utils import timezone

class EventSerializer(serializers.ModelSerializer):

    class Meta:
        model = Event
        fields = [
            'id',
            'event_code',
            'name',
            'venue',
            'category',
            'date_time',
            'ticket_price',
            'available_seats'
        ]

    def validate_ticket_price(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "Ticket price cannot be negative."
            )

        return value
    def validate_date_time(self, value):
        if value <= timezone.now():
            raise serializers.ValidationError(
                "Event date and time must be in the future."
            )

        return value