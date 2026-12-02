from io import StringIO

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from users.roles import RESTAURANT_ADMIN

from .models import Restaurant, Table


class RestaurantManagementTests(TestCase):
    def setUp(self):
        group, _created = Group.objects.get_or_create(name=RESTAURANT_ADMIN)
        self.user = get_user_model().objects.create_user(
            username="restaurant-admin", password="test-password"
        )
        self.user.groups.add(group)
        self.client.force_login(self.user)

    def test_restaurant_admin_cannot_add_a_table(self):
        restaurant = Restaurant.objects.create(
            name="Тестовый ресторан", address="Москва"
        )
        page = self.client.get(reverse("restaurant_manage_edit", args=[restaurant.pk]))
        self.assertNotContains(page, 'id="add-table-form"')
        self.assertContains(page, 'name="image"')
        self.assertContains(page, 'name="interior_image"')

        response = self.client.post(
            reverse("restaurant_manage_edit", args=[restaurant.pk]),
            {
                "name": restaurant.name,
                "description": "",
                "history": "",
                "mission": "",
                "values_text": "",
                "address": restaurant.address,
                "phone": "",
                "email": "",
                "opening_time": "10:00",
                "closing_time": "22:30",
                "is_active": "on",
                "tables-TOTAL_FORMS": "1",
                "tables-INITIAL_FORMS": "0",
                "tables-MIN_NUM_FORMS": "0",
                "tables-MAX_NUM_FORMS": "1000",
                "tables-0-number": "7",
                "tables-0-capacity": "4",
                "tables-0-is_active": "on",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(Table.objects.filter(restaurant=restaurant).exists())
        self.assertContains(
            response, "Добавлять новые столики через эту панель нельзя."
        )

    def test_restaurant_admin_can_delete_an_existing_table(self):
        restaurant = Restaurant.objects.create(
            name="Тестовый ресторан", address="Москва"
        )
        table = Table.objects.create(restaurant=restaurant, number=1, capacity=2)

        response = self.client.post(
            reverse("restaurant_manage_edit", args=[restaurant.pk]),
            {
                "name": restaurant.name,
                "description": "",
                "history": "",
                "mission": "",
                "values_text": "",
                "address": restaurant.address,
                "phone": "",
                "email": "",
                "opening_time": "10:00",
                "closing_time": "22:30",
                "is_active": "on",
                "tables-TOTAL_FORMS": "1",
                "tables-INITIAL_FORMS": "1",
                "tables-MIN_NUM_FORMS": "0",
                "tables-MAX_NUM_FORMS": "1000",
                "tables-0-id": str(table.pk),
                "tables-0-number": "1",
                "tables-0-capacity": "2",
                "tables-0-is_active": "on",
                "tables-0-DELETE": "on",
            },
        )

        self.assertRedirects(response, reverse("restaurant_manage_list"))
        self.assertFalse(Table.objects.filter(pk=table.pk).exists())

    def test_seed_demo_reuses_renamed_restaurant_and_hides_empty_duplicate(self):
        old_record = Restaurant.objects.create(
            name="Сад и соль",
            email="garden@tablo.local",
            address="Москва, ул. Петровка, 18",
        )
        duplicate = Restaurant.objects.create(
            name="Хлеб и соль",
            email="garden@tablo.local",
            address="Москва, ул. Петровка, 18",
        )

        call_command("seed_demo", stdout=StringIO())

        old_record.refresh_from_db()
        duplicate.refresh_from_db()
        self.assertEqual(old_record.name, "Хлеб и соль")
        self.assertFalse(old_record.image)
        self.assertFalse(old_record.interior_image)
        self.assertFalse(duplicate.is_active)
        self.assertEqual(
            Restaurant.objects.filter(email="garden@tablo.local").count(), 2
        )
