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
        verbose_name="Пользователь",
    )
    table = models.ForeignKey(
        "restaurants.Table",
        on_delete=models.PROTECT,
        related_name="reservations",
        verbose_name="Столик",
        null=True,
        blank=True,
    )
    restaurant = models.ForeignKey(
        "restaurants.Restaurant",
        on_delete=models.PROTECT,
        related_name="reservations",
        verbose_name="Ресторан",
    )
    date = models.DateField("Дата")
    start_time = models.TimeField("Время начала")
    end_time = models.TimeField("Время окончания")
    guests_count = models.PositiveSmallIntegerField("Количество гостей")
    phone = models.CharField("Телефон для связи", max_length=20, blank=True, default="")
    status = models.CharField(
        "Статус",
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    comment = models.TextField("Комментарий", blank=True)
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)

    class Meta:
        verbose_name = "Бронирование"
        verbose_name_plural = "Бронирования"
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
                errors["end_time"] = "Время окончания должно быть позже времени начала."
            elif self.restaurant_id and (
                self.start_time < self.restaurant.opening_time
                or self.end_time > self.restaurant.closing_time
            ):
                errors["start_time"] = (
                    "Бронирование должно полностью помещаться в график работы "
                    f"ресторана: {self.restaurant.opening_time:%H:%M}–"
                    f"{self.restaurant.closing_time:%H:%M}."
                )

        if self.guests_count and self.table_id:
            if self.guests_count > self.table.capacity:
                errors["guests_count"] = (
                    "Количество гостей превышает вместимость столика."
                )

        if self.table_id:
            if self.table.restaurant_id != self.restaurant_id:
                errors["table"] = "Столик должен относиться к выбранному ресторану."
            if not self.table.is_active:
                errors["table"] = "Этот столик сейчас недоступен."

            if not self.table.restaurant.is_active:
                errors["table"] = "Этот ресторан сейчас недоступен."

        active_statuses = [
            self.Status.PENDING,
            self.Status.CONFIRMED,
        ]

        if self.status in active_statuses and self.date and self.start_time:
            today = timezone.localdate()

            if self.date < today:
                errors["date"] = "Нельзя бронировать на прошедшую дату."

            elif self.date == today:
                current_time = timezone.localtime().time()

                if self.start_time <= current_time:
                    errors["start_time"] = (
                        "Нельзя забронировать столик на прошедшее время."
                    )

        if (
            self.table_id
            and self.date
            and self.start_time
            and self.end_time
            and self.start_time < self.end_time
            and self.status in active_statuses
        ):
            overlapping = Reservation.objects.filter(
                table_id=self.table_id,
                date=self.date,
                start_time__lt=self.end_time,
                end_time__gt=self.start_time,
                status__in=active_statuses,
            )

            if self.pk:
                overlapping = overlapping.exclude(pk=self.pk)

            if overlapping.exists():
                errors["start_time"] = (
                    "Этот столик уже забронирован на выбранное время."
                )

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return f"Бронирование №{self.pk}: " f"{self.date} {self.start_time}"
