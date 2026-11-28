import django.db.models.deletion
from django.db import migrations, models


def copy_restaurant_from_table(apps, schema_editor):
    Reservation = apps.get_model("bookings", "Reservation")
    for reservation in Reservation.objects.filter(
        restaurant__isnull=True
    ).select_related("table"):
        reservation.restaurant_id = reservation.table.restaurant_id
        reservation.save(update_fields=["restaurant"])


class Migration(migrations.Migration):
    dependencies = [
        (
            "bookings",
            "0002_alter_reservation_options_alter_reservation_comment_and_more",
        ),
        ("restaurants", "0003_alter_restaurant_options_alter_table_options_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="reservation",
            name="restaurant",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="reservations",
                to="restaurants.restaurant",
                verbose_name="Ресторан",
            ),
        ),
        migrations.RunPython(copy_restaurant_from_table, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="reservation",
            name="restaurant",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="reservations",
                to="restaurants.restaurant",
                verbose_name="Ресторан",
            ),
        ),
        migrations.AlterField(
            model_name="reservation",
            name="table",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="reservations",
                to="restaurants.table",
                verbose_name="Столик",
            ),
        ),
    ]
