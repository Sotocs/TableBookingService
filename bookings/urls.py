from django.urls import path

from . import views

urlpatterns = [
    path("manage/", views.booking_manage_list, name="booking_manage_list"),
    path("manage/add/", views.booking_manage_create, name="booking_manage_create"),
    path(
        "manage/<int:pk>/action/",
        views.booking_manage_action,
        name="booking_manage_action",
    ),
    path(
        "restaurant/<int:restaurant_id>/availability/",
        views.restaurant_availability,
        name="restaurant_availability",
    ),
    path("restaurant/<int:restaurant_id>/", views.reservation_page, name="reservation"),
    path("<int:pk>/edit/", views.edit_reservation, name="edit_reservation"),
    path("<int:pk>/cancel/", views.cancel_reservation, name="cancel_reservation"),
]
