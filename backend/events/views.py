from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.exceptions import PermissionDenied

from .models import Event
from .serializers import EventSerializer
from django.db.models import Q
class EventListView(APIView):

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]

        return [IsAuthenticated()]

    def get(self, request):
        events = Event.objects.all()

        search_query = request.query_params.get('search')
        if search_query:
            events = events.filter(Q(name__icontains=search_query) |Q(venue__icontains=search_query))

        category = request.query_params.get('category')
        if category:
            events = events.filter(category__iexact=category)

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