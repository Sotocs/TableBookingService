from datetime import time, timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from restaurants.models import Restaurant, Table
from users.roles import BOOKING_ADMIN

from .forms import DURATION_CHOICES, ReservationForm
from .models import Reservation


class BookingTests(TestCase):
    def setUp(self):
        self.restaurant = Restaurant.objects.create(
            name="Тестовый ресторан", address="Москва"
        )
        self.table_one = Table.objects.create(
            restaurant=self.restaurant, number=1, capacity=2
        )
        self.table_two = Table.objects.create(
            restaurant=self.restaurant, number=2, capacity=4
        )
        self.user = get_user_model().objects.create_user(
            username="guest", password="test-password"
        )
        self.booking_date = timezone.localdate() + timedelta(days=2)

    def test_availability_hides_a_table_with_overlapping_booking(self):
        Reservation.objects.create(
            user=self.user,
            restaurant=self.restaurant,
            table=self.table_one,
            date=self.booking_date,
            start_time=time(18, 0),
            end_time=time(19, 0),
            guests_count=2,
            status=Reservation.Status.PENDING,
        )

        response = self.client.get(
            reverse("restaurant_availability", args=[self.restaurant.pk]),
            {
                "date": self.booking_date.isoformat(),
                "start_time": "18:30",
                "duration_minutes": "60",
                "guests_count": "2",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["available_tables"], [{"number": 2, "capacity": 4}]
        )

    def test_duration_options_include_three_and_a_half_hours(self):
        self.assertIn(("210", "3 часа 30 минут"), DURATION_CHOICES)

    def test_booking_starting_late_is_rejected_by_restaurant_hours(self):
        form = ReservationForm(
            {
                "date": self.booking_date.isoformat(),
                "start_time": "23:36",
                "duration_minutes": "90",
                "guests_count": "4",
                "phone": "+7 999 000-00-00",
                "comment": "",
            },
            opening_time=time(10, 0),
            closing_time=time(23, 0),
        )

        self.assertFalse(form.is_valid())
        self.assertIn("start_time", form.errors)
        self.assertIn("графике ресторана", str(form.errors["start_time"]))

    def test_booking_form_saves_contact_phone(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("reservation", args=[self.restaurant.pk]),
            {
                "date": self.booking_date.isoformat(),
                "start_time": "20:00",
                "duration_minutes": "120",
                "guests_count": "2",
                "phone": "+7 999 000-00-00",
                "comment": "",
            },
        )

        self.assertRedirects(response, reverse("profile"))
        reservation = Reservation.objects.get(user=self.user)
        self.assertEqual(reservation.phone, "+7 999 000-00-00")

    def test_booking_admin_can_delete_confirmed_reservation(self):
        group, _created = Group.objects.get_or_create(name=BOOKING_ADMIN)
        admin_user = get_user_model().objects.create_user(
            username="booking-admin", password="test-password"
        )
        admin_user.groups.add(group)
        reservation = Reservation.objects.create(
            user=self.user,
            restaurant=self.restaurant,
            table=self.table_one,
            date=self.booking_date,
            start_time=time(18, 0),
            end_time=time(19, 0),
            guests_count=2,
            phone="+7 999 000-00-00",
            status=Reservation.Status.CONFIRMED,
        )
        self.client.force_login(admin_user)
        self.assertContains(
            self.client.get(reverse("booking_manage_list")), "+7 999 000-00-00"
        )

        response = self.client.post(
            reverse("booking_manage_action", args=[reservation.pk]),
            {"action": "delete"},
        )

        self.assertRedirects(response, reverse("booking_manage_list"))
        self.assertFalse(Reservation.objects.filter(pk=reservation.pk).exists())
