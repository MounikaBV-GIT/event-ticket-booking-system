from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status


from django.db import transaction
from django.db.models import F
from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from events.models import Event
from .models import Booking
from .serializers import BookingSerializer

class BookingCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        event_id = request.data.get('event')
        ticket_count = request.data.get('ticket_count')

        try:
            ticket_count = int(ticket_count)
        except (TypeError, ValueError):
            return Response(
                {'error': 'Enter a valid ticket count.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if ticket_count < 1:
            return Response(
                {'error': 'At least one ticket must be booked.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            event = Event.objects.get(id=event_id)
        except (Event.DoesNotExist, ValueError, TypeError):
            return Response(
                {'error': 'Event not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if event.date_time <= timezone.now():
            return Response(
                {'error': 'Cannot book a past event.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        with transaction.atomic():
            updated = Event.objects.filter(
                id=event.id,
                available_seats__gte=ticket_count
            ).update(
                available_seats=F('available_seats') - ticket_count
            )

            if updated == 0:
                return Response(
                    {'error': 'Not enough seats available.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            total_price = event.ticket_price * ticket_count

            booking = Booking.objects.create(
                user=request.user,
                event=event,
                ticket_count=ticket_count,
                total_price=total_price
            )

        return Response(
            {
                'message': 'Booking successful.',
                'booking_id': booking.id,
                'event': event.name,
                'ticket_count': booking.ticket_count,
                'total_price': str(booking.total_price),
                'status': booking.status
            },
            status=status.HTTP_201_CREATED
        )
    def get(self, request):
        bookings = Booking.objects.filter(
            user=request.user
        ).select_related('event').order_by('-booked_at')

        serializer = BookingSerializer(bookings, many=True)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )
class BookingCancelView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, booking_id):
        with transaction.atomic():
            try:
                booking = Booking.objects.select_for_update().get(
                    id=booking_id,
                    user=request.user
                )
            except Booking.DoesNotExist:
                return Response(
                    {'error': 'Booking not found.'},
                    status=status.HTTP_404_NOT_FOUND
                )

            if booking.status == Booking.Status.CANCELLED:
                return Response(
                    {'error': 'Booking is already cancelled.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if booking.event.date_time <= timezone.now():
                return Response(
                    {'error': 'Cannot cancel booking after the event has started.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            Event.objects.filter(id=booking.event_id).update(
                available_seats=F('available_seats') + booking.ticket_count
            )

            booking.status = Booking.Status.CANCELLED
            booking.save(update_fields=['status'])

        return Response(
            {'message': 'Booking cancelled successfully.'},
            status=status.HTTP_200_OK
        )