from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.exceptions import PermissionDenied
from django.utils import timezone
from .models import Event
from .serializers import EventSerializer
from django.db.models import Q
class EventListView(APIView):

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]

        return [IsAuthenticated()]

    def get(self, request):
        events = Event.objects.filter(date_time__gt=timezone.now())

        search_query = request.query_params.get('search')
        if search_query:
            events = events.filter(Q(name__icontains=search_query) |Q(venue__icontains=search_query))

        category = request.query_params.get('category')
        if category:
            events = events.filter(category__iexact=category)
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')

        if start_date:
            events = events.filter(date_time__date__gte=start_date)

        if end_date:
            events = events.filter(date_time__date__lte=end_date)
        min_price = request.query_params.get('min_price')
        max_price = request.query_params.get('max_price')

        if min_price:
            events = events.filter(ticket_price__gte=min_price)

        if max_price:
            events = events.filter(ticket_price__lte=max_price)
        serializer = EventSerializer(events, many=True)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    def post(self, request):
        if not request.user.is_staff:
            raise PermissionDenied(
                "Only administrators can create events."
            )

        serializer = EventSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )

class EventDetailView(APIView):

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]

        return [IsAuthenticated()]

    def get_object(self, event_id):
        try:
            return Event.objects.get(id=event_id)
        except Event.DoesNotExist:
            return None

    def get(self, request, event_id):
        event = self.get_object(event_id)

        if event is None:
            return Response(
                {"error": "Event not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = EventSerializer(event)
        return Response(serializer.data)

    def put(self, request, event_id):
        return self.update_event(request, event_id, partial=False)

    def patch(self, request, event_id):
        return self.update_event(request, event_id, partial=True)

    def update_event(self, request, event_id, partial):
        if not request.user.is_staff:
            raise PermissionDenied(
                "Only administrators can update events."
            )

        event = self.get_object(event_id)

        if event is None:
            return Response(
                {"error": "Event not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = EventSerializer(
            event,
            data=request.data,
            partial=partial
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data)
    
    def delete(self, request, event_id):
        if not request.user.is_staff:
            raise PermissionDenied(
                "Only administrators can delete events."
            )

        event = self.get_object(event_id)

        if event is None:
            return Response(
                {"error": "Event not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        event.delete()

        return Response(status=status.HTTP_204_NO_CONTENT)

class AddSeatsView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, event_id):
        if not request.user.is_staff:
            raise PermissionDenied(
                "Only administrators can add seats."
            )

        try:
            event = Event.objects.get(id=event_id)
        except Event.DoesNotExist:
            return Response(
                {'error': 'Event not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        seats = request.data.get('seats')

        if (
            isinstance(seats, bool)
            or not isinstance(seats, int)
            or seats <= 0
        ):
            return Response(
                {'error': 'Seats must be a positive whole number.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        event.available_seats += seats
        event.save(update_fields=['available_seats'])

        return Response(
            {
                'message': 'Seats added successfully.',
                'available_seats': event.available_seats
            },
            status=status.HTTP_200_OK
        )