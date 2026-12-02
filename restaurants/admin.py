from django.contrib import admin

from .models import Restaurant, Service, Table, TeamMember


class TableInline(admin.TabularInline):
    model = Table
    extra = 0

    def has_add_permission(self, request, obj=None):
        return False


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

    def has_add_permission(self, request):
        return False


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
