from django.contrib import admin

from .models import Feedback, Restaurant, Service, Table, TeamMember


class TableInline(admin.TabularInline):
    model = Table
    extra = 1


class ServiceInline(admin.TabularInline):
    model = Service
    extra = 0


class TeamMemberInline(admin.TabularInline):
    model = TeamMember
    extra = 0


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ("name", "address", "phone", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "address", "email")
    inlines = [TableInline, ServiceInline, TeamMemberInline]


@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    list_display = ("number", "restaurant", "capacity", "is_active")
    list_filter = ("restaurant", "is_active")
    search_fields = ("restaurant__name",)


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("title", "restaurant", "is_active", "order")
    list_filter = ("restaurant", "is_active")
    search_fields = ("title", "description")


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ("name", "position", "restaurant", "is_active")
    list_filter = ("restaurant", "is_active")
    search_fields = ("name", "position")


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "restaurant", "created_at", "is_read")
    list_filter = ("is_read", "restaurant", "created_at")
    search_fields = ("name", "email", "message")
    readonly_fields = ("created_at",)
