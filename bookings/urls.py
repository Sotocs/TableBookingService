from django.urls import path

from . import views

urlpatterns = [
    path("restaurant/<int:restaurant_id>/", views.reservation_page, name="reservation"),
    path("<int:pk>/edit/", views.edit_reservation, name="edit_reservation"),
    path("<int:pk>/cancel/", views.cancel_reservation, name="cancel_reservation"),
]
