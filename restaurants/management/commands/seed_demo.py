from datetime import time

from django.core.management.base import BaseCommand

from restaurants.models import Restaurant, Service, Table, TeamMember

DEMO_RESTAURANTS = [
    {
        "name": "Хлеб и соль",
        "address": "Москва, ул. Петровка, 18",
        "phone": "+7 495 555-01-18",
        "email": "garden@tablo.local",
        "opening_time": time(10, 0),
        "closing_time": time(23, 0),
        "description": "Сезонная кухня и тихий зелёный двор в самом центре города.",
        "history": (
            "Небольшое городское бистро, выросшее из идеи готовить просто и по сезону."
        ),
        "mission": (
            "Соединять локальные продукты, гостеприимство и спокойный городской ритм."
        ),
        "values_text": "Свежие продукты, уважение к гостям и внимание к деталям.",
        "services": ["Веранда", "Вегетарианское меню", "Частные ужины"],
    },
    {
        "name": "Тихий берег",
        "address": "Москва, Берсеневская наб., 6",
        "phone": "+7 495 555-02-06",
        "email": "river@tablo.local",
        "opening_time": time(10, 0),
        "closing_time": time(23, 0),
        "description": "Рыбный ресторан с видом на воду и меню короткого улова.",
        "history": (
            "Мы открыли двери у набережной, чтобы каждый ужин был "
            "маленьким путешествием."
        ),
        "mission": "Знакомить гостей с сезонной рыбой и честной кухней.",
        "values_text": "Свежесть, устойчивый выбор и бережное отношение к природе.",
        "services": ["Вид на реку", "Детское меню", "Парковка"],
    },
    {
        "name": "Печь № 7",
        "address": "Москва, ул. Лесная, 7",
        "phone": "+7 495 555-03-07",
        "email": "oven@tablo.local",
        "opening_time": time(10, 0),
        "closing_time": time(23, 0),
        "description": "Тёплый ресторан с дровяной печью, хлебом и блюдами на огне.",
        "history": (
            "Семейная пекарня стала местом долгих обедов и встреч за общим столом."
        ),
        "mission": "Создавать простую еду с характером и собирать людей вместе.",
        "values_text": "Ремесло, щедрые порции и хлеб из печи каждый день.",
        "services": ["Банкеты", "Свежая выпечка", "Детский уголок"],
    },
]


class Command(BaseCommand):
    help = "Создаёт демонстрационные рестораны, услуги, команду и столики."

    def handle(self, *args, **options):
        for item in DEMO_RESTAURANTS:
            service_titles = item["services"]
            restaurant_fields = {
                key: value for key, value in item.items() if key != "services"
            }
            matches = Restaurant.objects.filter(email=item["email"]).order_by("pk")
            restaurant = matches.first()
            if restaurant is None:
                restaurant = (
                    Restaurant.objects.filter(name=item["name"]).order_by("pk").first()
                )
            created = restaurant is None
            if created:
                restaurant = Restaurant()
            for field, value in restaurant_fields.items():
                setattr(restaurant, field, value)
            restaurant.is_active = True
            restaurant.save()

            for duplicate in matches.exclude(pk=restaurant.pk):
                has_live_reservations = duplicate.reservations.filter(
                    status__in=("pending", "confirmed")
                ).exists()
                if not has_live_reservations:
                    duplicate.is_active = False
                    duplicate.save(update_fields=["is_active"])

            for number, capacity in enumerate((2, 2, 4, 4, 6, 6), start=1):
                Table.objects.update_or_create(
                    restaurant=restaurant,
                    number=number,
                    defaults={"capacity": capacity, "is_active": True},
                )
            for order, title in enumerate(service_titles, start=1):
                Service.objects.update_or_create(
                    restaurant=restaurant,
                    title=title,
                    defaults={
                        "description": f"{title} для комфортного визита.",
                        "is_active": True,
                        "order": order,
                    },
                )
            TeamMember.objects.update_or_create(
                restaurant=restaurant,
                name="Алексей Смирнов",
                defaults={
                    "position": "Шеф-повар",
                    "description": "Отвечает за сезонное меню и кухню ресторана.",
                    "is_active": True,
                    "order": 1,
                },
            )
            label = "создан" if created else "обновлён"
            self.stdout.write(f"{restaurant.name}: {label}")
        self.stdout.write(self.style.SUCCESS("Демо-данные готовы."))
