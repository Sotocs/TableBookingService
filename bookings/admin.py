from django.contrib import admin

from .models import Reservation


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "table",
        "restaurant",
        "date",
        "start_time",
        "end_time",
        "guests_count",
        "phone",
        "status",
    )
    list_filter = ("status", "date", "restaurant")
    search_fields = (
        "user__username",
        "user__email",
        "phone",
        "restaurant__name",
    )
    readonly_fields = ("created_at",)
    date_hierarchy = "date"
