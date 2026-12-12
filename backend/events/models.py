from django.db import models


class Event(models.Model):

    class Category(models.TextChoices):
        CONFERENCE = 'CONFERENCE', 'Conference'
        CONCERT = 'CONCERT', 'Concert'
        SPORTS = 'SPORTS', 'Sports'
        THEATRE = 'THEATRE', 'Theatre'

    event_code = models.CharField(
        max_length=20,
        unique=True
    )

    name = models.CharField(max_length=200)

    venue = models.CharField(max_length=200)

    category = models.CharField(
        max_length=20,
        choices=Category.choices
    )

    date_time = models.DateTimeField()

    ticket_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    available_seats = models.PositiveIntegerField()

    def __str__(self):
        return self.name