from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("restaurants/<int:pk>/", views.restaurant_detail, name="restaurant_detail"),
    path("feedback/", views.feedback, name="feedback"),
]
