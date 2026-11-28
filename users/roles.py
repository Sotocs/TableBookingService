RESTAURANT_ADMIN = "Администратор ресторанов"
BOOKING_ADMIN = "Администратор бронирований"


def has_role(user, role):
    return user.is_authenticated and (
        user.is_superuser or user.groups.filter(name=role).exists()
    )


def role_context(request):
    user = request.user
    return {
        "can_manage_restaurants": has_role(user, RESTAURANT_ADMIN),
        "can_manage_bookings": has_role(user, BOOKING_ADMIN),
    }
