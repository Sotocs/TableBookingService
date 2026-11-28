
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.utils import timezone


class Reservation(models.Model):

    class Status(models.TextChoices):
        PENDING = "pending", "Ожидает подтверждения"
        CONFIRMED = "confirmed", "Подтверждено"
        CANCELLED = "cancelled", "Отменено"
        COMPLETED = "completed", "Завершено"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reservations",
    )
    table = models.ForeignKey(
        "restaurants.Table",
        on_delete=models.PROTECT,
        related_name="reservations",
    )
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    guests_count = models.PositiveSmallIntegerField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "start_time"]
        constraints = [
            models.CheckConstraint(
                condition=Q(guests_count__gt=0),
                name="reservation_guests_positive",
            ),
        ]

    def clean(self):
        super().clean()

        errors = {}

        if self.start_time and self.end_time:
            if self.start_time >= self.end_time:
                errors["end_time"] = (
                    "Время окончания должно быть позже времени начала."
                )

        if self.guests_count and self.table_id:
            if self.guests_count > self.table.capacity:
                errors["guests_count"] = (
                    "Количество гостей превышает вместимость столика."
                )

        if self.date and self.start_time:
            if (
                self.date == timezone.localdate()
                and self.start_time <= timezone.localtime().time()
            ):
                errors["start_time"] = (
                    "Нельзя забронировать столик на прошедшее время."
                )

        if (
            self.table_id
            and self.date
            and self.start_time
            and self.end_time
            and self.start_time < self.end_time
            and self.status != self.Status.CANCELLED
        ):
            overlapping = Reservation.objects.filter(
                table_id=self.table_id,
                date=self.date,
                start_time__lt=self.end_time,
                end_time__gt=self.start_time,
            ).exclude(status=self.Status.CANCELLED)

            if self.pk:
                overlapping = overlapping.exclude(pk=self.pk)

            if overlapping.exists():
                errors["start_time"] = (
                    "Этот столик уже забронирован на выбранное время."
                )

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return (
            f"Бронирование №{self.pk}: "
            f"{self.date} {self.start_time}"
        )
