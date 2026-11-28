from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand

from users.roles import BOOKING_ADMIN, RESTAURANT_ADMIN


class Command(BaseCommand):
    help = "Создаёт группы для ролей приложения."

    def handle(self, *args, **options):
        for role in (RESTAURANT_ADMIN, BOOKING_ADMIN):
            Group.objects.get_or_create(name=role)
            self.stdout.write(f"Группа «{role}» готова.")
        self.stdout.write(
            self.style.SUCCESS(
                "Назначайте группы пользователям через Django Admin > Пользователи."
            )
        )
