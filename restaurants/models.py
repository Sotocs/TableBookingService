from datetime import time

from django.core.exceptions import ValidationError
from django.db import models


class Restaurant(models.Model):
    name = models.CharField("Название", max_length=150)
    description = models.TextField("Описание", blank=True)
    history = models.TextField("История", blank=True)
    mission = models.TextField("Миссия", blank=True)
    values_text = models.TextField("Ценности", blank=True)
    address = models.CharField("Адрес", max_length=255)
    phone = models.CharField("Телефон", max_length=20, blank=True)
    email = models.EmailField("Электронная почта", blank=True)
    opening_time = models.TimeField("Время открытия", default=time(10, 0))
    closing_time = models.TimeField("Время закрытия", default=time(23, 0))
    image = models.ImageField(
        "Фото экстерьера",
        upload_to="restaurants/",
        blank=True,
    )
    interior_image = models.ImageField(
        "Фото интерьера",
        upload_to="restaurants/interiors/",
        blank=True,
    )
    interior_image_2 = models.ImageField(
        "Фото интерьера 2",
        upload_to="restaurants/interiors/",
        blank=True,
    )
    interior_image_3 = models.ImageField(
        "Фото интерьера 3",
        upload_to="restaurants/interiors/",
        blank=True,
    )
    is_active = models.BooleanField("Активен", default=True)
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)

    class Meta:
        verbose_name = "Ресторан"
        verbose_name_plural = "Рестораны"
        ordering = ["name"]

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        if self.opening_time and self.closing_time:
            if self.opening_time >= self.closing_time:
                raise ValidationError(
                    {"closing_time": "Время закрытия должно быть позже открытия."}
                )


class Table(models.Model):
    restaurant = models.ForeignKey(
        Restaurant,
        on_delete=models.CASCADE,
        related_name="tables",
        verbose_name="Ресторан",
    )
    number = models.PositiveIntegerField("Номер столика")
    capacity = models.PositiveSmallIntegerField("Количество мест")
    is_active = models.BooleanField("Доступен", default=True)

    class Meta:
        verbose_name = "Столик"
        verbose_name_plural = "Столики"
        ordering = ["restaurant", "number"]
        constraints = [
            models.UniqueConstraint(
                fields=["restaurant", "number"],
                name="unique_table_number_per_restaurant",
            ),
            models.CheckConstraint(
                condition=models.Q(capacity__gt=0),
                name="table_capacity_positive",
            ),
        ]

    def __str__(self):
        return (
            f"{self.restaurant.name}: " f"столик №{self.number} ({self.capacity} мест)"
        )


class Service(models.Model):
    restaurant = models.ForeignKey(
        Restaurant,
        on_delete=models.CASCADE,
        related_name="services",
        verbose_name="Ресторан",
    )
    title = models.CharField("Название услуги", max_length=150)
    description = models.TextField("Описание")
    image = models.ImageField(
        "Изображение",
        upload_to="services/",
        blank=True,
    )
    is_active = models.BooleanField("Отображать на сайте", default=True)
    order = models.PositiveSmallIntegerField("Порядок отображения", default=0)

    class Meta:
        verbose_name = "Услуга"
        verbose_name_plural = "Услуги"
        ordering = ["order", "title"]

    def __str__(self):
        return f"{self.restaurant.name}: {self.title}"


class TeamMember(models.Model):
    restaurant = models.ForeignKey(
        Restaurant,
        on_delete=models.CASCADE,
        related_name="team_members",
        verbose_name="Ресторан",
    )
    name = models.CharField("Имя сотрудника", max_length=150)
    position = models.CharField("Должность", max_length=150)
    description = models.TextField("Описание", blank=True)
    photo = models.ImageField(
        "Фотография",
        upload_to="team/",
        blank=True,
    )
    is_active = models.BooleanField("Отображать на сайте", default=True)
    order = models.PositiveSmallIntegerField("Порядок отображения", default=0)

    class Meta:
        verbose_name = "Сотрудник"
        verbose_name_plural = "Сотрудники"
        ordering = ["order", "name"]

    def __str__(self):
        return f"{self.name} — {self.position}"
