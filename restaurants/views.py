from django.contrib import messages
from django.db import transaction
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render

from users.permissions import role_required
from users.roles import RESTAURANT_ADMIN

from .forms import RestaurantSiteForm, TableFormSet
from .models import Restaurant


def home(request):
    restaurants = Restaurant.objects.filter(is_active=True).prefetch_related("services")
    return render(
        request,
        "restaurants/home.html",
        {"restaurants": restaurants},
    )


def restaurant_detail(request, pk):
    restaurant = get_object_or_404(
        Restaurant.objects.prefetch_related("services", "team_members", "tables"),
        pk=pk,
        is_active=True,
    )
    return render(request, "restaurants/detail.html", {"restaurant": restaurant})


def terms(request):
    return render(request, "terms.html")


@role_required(RESTAURANT_ADMIN)
def restaurant_manage_list(request):
    restaurants = Restaurant.objects.all().prefetch_related("tables")
    return render(
        request,
        "restaurants/manage_list.html",
        {"restaurants": restaurants},
    )


@role_required(RESTAURANT_ADMIN)
def restaurant_manage_form(request, pk=None):
    restaurant = (
        get_object_or_404(Restaurant, pk=pk) if pk is not None else Restaurant()
    )
    form = RestaurantSiteForm(
        request.POST or None,
        request.FILES or None,
        instance=restaurant,
    )
    table_formset = TableFormSet(request.POST or None, instance=restaurant)
    if request.method == "POST" and form.is_valid() and table_formset.is_valid():
        try:
            with transaction.atomic():
                restaurant = form.save()
                table_formset.instance = restaurant
                table_formset.save()
        except ProtectedError:
            messages.error(
                request,
                "Столик уже используется в бронировании и не может быть удалён.",
            )
        else:
            messages.success(request, "Данные ресторана сохранены.")
            return redirect("restaurant_manage_list")
    return render(
        request,
        "restaurants/manage_form.html",
        {
            "form": form,
            "table_formset": table_formset,
            "restaurant": restaurant,
        },
    )


@role_required(RESTAURANT_ADMIN)
def restaurant_manage_delete(request, pk):
    restaurant = get_object_or_404(Restaurant, pk=pk)
    if request.method == "POST":
        try:
            restaurant.delete()
        except ProtectedError:
            messages.error(
                request,
                "Ресторан нельзя удалить: у его столиков есть бронирования.",
            )
        else:
            messages.success(request, "Ресторан удалён.")
    return redirect("restaurant_manage_list")
