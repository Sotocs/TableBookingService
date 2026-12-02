from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("restaurants", "0005_restaurant_interior_image_alter_restaurant_image"),
    ]

    operations = [
        migrations.AddField(
            model_name="restaurant",
            name="interior_image_2",
            field=models.ImageField(
                blank=True,
                upload_to="restaurants/interiors/",
                verbose_name="Фото интерьера 2",
            ),
        ),
        migrations.AddField(
            model_name="restaurant",
            name="interior_image_3",
            field=models.ImageField(
                blank=True,
                upload_to="restaurants/interiors/",
                verbose_name="Фото интерьера 3",
            ),
        ),
    ]
