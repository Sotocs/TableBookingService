from django.contrib import admin

from .models import Reservation


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "table",
        "date",
        "start_time",
        "end_time",
        "guests_count",
        "status",
    )
    list_filter = ("status", "date")
    search_fields = ("user__username",)
    list_editable = ("status",)