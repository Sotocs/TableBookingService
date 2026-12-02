from django.urls import path

from . import views

urlpatterns = [
    path(
        "manage/restaurants/",
        views.restaurant_manage_list,
        name="restaurant_manage_list",
    ),
    path(
        "manage/restaurants/add/",
        views.restaurant_manage_form,
        name="restaurant_manage_add",
    ),
    path(
        "manage/restaurants/<int:pk>/edit/",
        views.restaurant_manage_form,
        name="restaurant_manage_edit",
    ),
    path(
        "manage/restaurants/<int:pk>/delete/",
        views.restaurant_manage_delete,
        name="restaurant_manage_delete",
    ),
    path("", views.home, name="home"),
    path("restaurants/<int:pk>/", views.restaurant_detail, name="restaurant_detail"),
    path("terms/", views.terms, name="terms"),
]
