from django.contrib import admin

from .models import Restaurant, Table


class TableInline(admin.TabularInline):
    model = Table
    extra = 1


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ("name", "address", "phone", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "address")
    inlines = [TableInline]


@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    list_display = ("number", "restaurant", "capacity", "is_active")
    list_filter = ("restaurant", "is_active")