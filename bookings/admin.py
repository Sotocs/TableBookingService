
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
    list_filter = ("status", "date", "table__restaurant")
    search_fields = (
        "user__username",
        "user__email",
        "table__restaurant__name",
    )
    readonly_fields = ("created_at",)
    date_hierarchy = "date"
