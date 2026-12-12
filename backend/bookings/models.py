
from django.db import models
from django.conf import settings
from django.utils import timezone
from events.models import Event
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError

class Booking(models.Model):

    class Status(models.TextChoices):
        CONFIRMED = 'CONFIRMED', 'Confirmed'
        CANCELLED = 'CANCELLED', 'Cancelled'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE
    )

    ticket_count = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    total_price = models.DecimalField(max_digits=10,decimal_places=2,validators=[MinValueValidator(0)])

    booked_at = models.DateTimeField(default=timezone.now)

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.CONFIRMED
    )

    def __str__(self):
        return f"Booking {self.id} - {self.user.username}"
    def clean(self):
        super().clean()

        if self.event and self.event.date_time <= timezone.now():
            raise ValidationError({
                'event': 'Cannot book tickets for an event that has already started.'
            })
        if self.event and self.ticket_count:
            if self.ticket_count > self.event.available_seats:
                raise ValidationError({
                    'ticket_count': 'Not enough seats available for this booking.'
                })
