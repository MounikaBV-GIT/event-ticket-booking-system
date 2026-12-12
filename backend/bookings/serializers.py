from rest_framework import serializers
from .models import Booking


class BookingSerializer(serializers.ModelSerializer):
    event_name = serializers.CharField(
        source='event.name',
        read_only=True
    )

    event_date_time = serializers.DateTimeField(
        source='event.date_time',
        read_only=True
    )

    class Meta:
        model = Booking
        fields = [
            'id',
            'event',
            'event_name',
            'event_date_time',
            'ticket_count',
            'total_price',
            'booked_at',
            'status'
        ]