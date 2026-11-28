from datetime import datetime, timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from restaurants.models import Restaurant, Table
from .forms import ReservationForm
from .models import Reservation


def reservation_page(request, restaurant_id):
    restaurant = get_object_or_404(Restaurant, pk=restaurant_id, is_active=True)
    form = ReservationForm(request.POST or None, restaurant=restaurant)
    available_tables = Table.objects.filter(restaurant=restaurant, is_active=True)
    selected_date = request.GET.get("date")
    selected_time = request.GET.get("time")
    guests = request.GET.get("guests")
    if selected_date and selected_time:
        try:
            day = datetime.strptime(selected_date, "%Y-%m-%d").date()
            start = datetime.strptime(selected_time, "%H:%M").time()
            end = (datetime.combine(day, start) + timedelta(hours=2)).time()
            busy_ids = Reservation.objects.filter(
                date=day,
                start_time__lt=end,
                end_time__gt=start,
                status__in=(Reservation.Status.PENDING, Reservation.Status.CONFIRMED),
                table__restaurant=restaurant,
            ).values_list("table_id", flat=True)
            available_tables = available_tables.exclude(pk__in=busy_ids)
            if guests and guests.isdigit():
                available_tables = available_tables.filter(capacity__gte=int(guests))
        except ValueError:
            messages.error(request, "Укажите дату и время в корректном формате.")

    if request.method == "POST" and form.is_valid():
        if not request.user.is_authenticated:
            request.session["reservation_data"] = {
                key: str(value) for key, value in form.cleaned_data.items()
                if key != "table"
            }
            request.session["reservation_data"]["table_id"] = (
                form.cleaned_data["table"].pk
            )
            request.session["reservation_restaurant_id"] = restaurant.pk
            return redirect("login")
        data = form.cleaned_data
        end = (
            datetime.combine(data["date"], data["start_time"])
            + timedelta(hours=2)
        ).time()
        reservation = Reservation(
            user=request.user,
            table=data["table"],
            date=data["date"],
            start_time=data["start_time"],
            end_time=end,
            guests_count=data["guests_count"],
            comment=data["comment"],
        )
        try:
            with transaction.atomic():
                reservation.full_clean()
                reservation.save()
        except ValidationError as error:
            for errors in error.message_dict.values():
                for message in errors:
                    form.add_error(None, message)
        else:
            messages.success(request, "Бронирование создано и ожидает подтверждения.")
            return redirect("profile")
    return render(request, "bookings/reservation.html", {
        "restaurant": restaurant,
        "form": form,
        "available_tables": available_tables,
        "selected_date": selected_date,
        "selected_time": selected_time,
    })


@login_required
def profile(request):
    pending = request.session.pop("reservation_data", None)
    restaurant_id = request.session.pop("reservation_restaurant_id", None)
    if pending and restaurant_id:
        try:
            table = Table.objects.get(
                pk=pending["table_id"],
                restaurant_id=restaurant_id,
                is_active=True,
            )
            date = datetime.strptime(pending["date"], "%Y-%m-%d").date()
            start_time = datetime.strptime(pending["start_time"], "%H:%M:%S").time()
            reservation = Reservation(
                user=request.user,
                table=table,
                date=date,
                start_time=start_time,
                end_time=(
                    datetime.combine(date, start_time) + timedelta(hours=2)
                ).time(),
                guests_count=int(pending["guests_count"]),
                comment=pending.get("comment", ""),
            )
            reservation.full_clean()
            reservation.save()
            messages.success(request, "Бронирование создано и ожидает подтверждения.")
        except (KeyError, ValueError, Table.DoesNotExist, ValidationError):
            messages.error(
                request,
                "Не удалось завершить бронирование. Создайте его ещё раз.",
            )
    reservations = Reservation.objects.filter(user=request.user).select_related(
        "table__restaurant"
    )
    return render(request, "bookings/profile.html", {"reservations": reservations})


@login_required
def edit_reservation(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk, user=request.user)
    active_statuses = (Reservation.Status.PENDING, Reservation.Status.CONFIRMED)
    if reservation.status not in active_statuses:
        messages.error(request, "Это бронирование нельзя изменить.")
        return redirect("profile")
    restaurant = reservation.table.restaurant
    initial = {
        "date": reservation.date,
        "start_time": reservation.start_time,
        "guests_count": reservation.guests_count,
        "table": reservation.table,
        "comment": reservation.comment,
    }
    form = ReservationForm(request.POST or None, restaurant=restaurant, initial=initial)
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        reservation.table = data["table"]
        reservation.date = data["date"]
        reservation.start_time = data["start_time"]
        reservation.end_time = (
            datetime.combine(data["date"], data["start_time"])
            + timedelta(hours=2)
        ).time()
        reservation.guests_count = data["guests_count"]
        reservation.comment = data["comment"]
        try:
            reservation.full_clean()
            reservation.save()
        except ValidationError as error:
            for errors in error.message_dict.values():
                for message in errors:
                    form.add_error(None, message)
        else:
            messages.success(request, "Бронирование обновлено.")
            return redirect("profile")
    return render(
        request,
        "bookings/reservation.html",
        {"restaurant": restaurant, "form": form, "editing": True},
    )


@login_required
def cancel_reservation(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk, user=request.user)
    active_statuses = (Reservation.Status.PENDING, Reservation.Status.CONFIRMED)
    if request.method == "POST" and reservation.status in active_statuses:
        reservation.status = Reservation.Status.CANCELLED
        reservation.save(update_fields=["status"])
        messages.success(request, "Бронирование отменено.")
    return redirect("profile")
