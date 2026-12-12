from django.urls import path
from .views import BookingCreateView,BookingCancelView

urlpatterns = [
    path('', BookingCreateView.as_view(), name='booking-create'),
    path('<int:booking_id>/cancel/', BookingCancelView.as_view(), name='booking-cancel'),
]