from datetime import date as parse_date
from datetime import datetime
from datetime import time as parse_time
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from restaurants.models import Restaurant, Table
from users.permissions import role_required
from users.roles import BOOKING_ADMIN

from .admin_forms import StaffReservationForm
from .forms import DURATION_CHOICES, ReservationForm
from .models import Reservation


def reservation_page(request, restaurant_id):
    restaurant = get_object_or_404(Restaurant, pk=restaurant_id, is_active=True)
    form = ReservationForm(
        request.POST or None,
        opening_time=restaurant.opening_time,
        closing_time=restaurant.closing_time,
    )
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        if not request.user.is_authenticated:
            request.session["reservation_data"] = {
                key: str(data[key])
                for key in (
                    "date",
                    "start_time",
                    "duration_minutes",
                    "guests_count",
                    "phone",
                    "comment",
                )
            }
            request.session["reservation_restaurant_id"] = restaurant.pk
            return redirect("login")
        reservation = Reservation(
            user=request.user,
            restaurant=restaurant,
            date=data["date"],
            start_time=data["start_time"],
            end_time=data["end_time"],
            guests_count=data["guests_count"],
            phone=data["phone"],
            comment=data["comment"],
        )
        try:
            with transaction.atomic():
                reservation.full_clean()
                reservation.save()
        except ValidationError as error:
            for message in error.messages:
                form.add_error(None, message)
        else:
            messages.success(
                request,
                "Заявка отправлена. Администратор назначит столик и подтвердит бронь.",
            )
            return redirect("profile")
    return render(
        request,
        "bookings/reservation.html",
        {"restaurant": restaurant, "form": form},
    )


def restaurant_availability(request, restaurant_id):
    restaurant = get_object_or_404(Restaurant, pk=restaurant_id, is_active=True)
    try:
        booking_date = parse_date.fromisoformat(request.GET["date"])
        start_time = parse_time.fromisoformat(request.GET["start_time"])
        duration = int(request.GET["duration_minutes"])
        guests_count = int(request.GET["guests_count"])
    except (KeyError, TypeError, ValueError):
        return JsonResponse(
            {"error": "Заполните дату, время и число гостей."}, status=400
        )

    allowed_durations = {int(value) for value, _label in DURATION_CHOICES}
    if (
        booking_date <= timezone.localdate()
        or duration not in allowed_durations
        or guests_count < 1
    ):
        return JsonResponse({"error": "Проверьте параметры бронирования."}, status=400)

    end = datetime.combine(booking_date, start_time) + timedelta(minutes=duration)
    if (
        end.date() != booking_date
        or start_time < restaurant.opening_time
        or end.time() > restaurant.closing_time
    ):
        return JsonResponse(
            {
                "error": (
                    "Выберите время в графике ресторана: "
                    f"{restaurant.opening_time:%H:%M}–"
                    f"{restaurant.closing_time:%H:%M}."
                )
            },
            status=400,
        )

    busy_table_ids = Reservation.objects.filter(
        restaurant=restaurant,
        date=booking_date,
        status__in=(Reservation.Status.PENDING, Reservation.Status.CONFIRMED),
        start_time__lt=end.time(),
        end_time__gt=start_time,
        table__isnull=False,
    ).values_list("table_id", flat=True)
    tables = (
        Table.objects.filter(
            restaurant=restaurant,
            is_active=True,
            capacity__gte=guests_count,
        )
        .exclude(pk__in=busy_table_ids)
        .order_by("number")
    )
    available_tables = [
        {"number": table.number, "capacity": table.capacity} for table in tables
    ]
    return JsonResponse(
        {"available_tables": available_tables, "count": len(available_tables)}
    )


@login_required
def profile(request):
    pending = request.session.pop("reservation_data", None)
    restaurant_id = request.session.pop("reservation_restaurant_id", None)
    if pending and restaurant_id:
        try:
            restaurant = Restaurant.objects.get(pk=restaurant_id, is_active=True)
            date_value = datetime.strptime(pending["date"], "%Y-%m-%d").date()
            start_time = datetime.strptime(pending["start_time"], "%H:%M:%S").time()
            end_time = (
                datetime.combine(date_value, start_time)
                + timedelta(minutes=int(pending["duration_minutes"]))
            ).time()
            reservation = Reservation(
                user=request.user,
                restaurant=restaurant,
                date=date_value,
                start_time=start_time,
                end_time=end_time,
                guests_count=int(pending["guests_count"]),
                phone=pending["phone"],
                comment=pending.get("comment", ""),
            )
            reservation.full_clean()
            reservation.save()
            messages.success(request, "Заявка отправлена администратору ресторана.")
        except (
            KeyError,
            ValueError,
            Restaurant.DoesNotExist,
            ValidationError,
        ):
            messages.error(request, "Не удалось создать заявку. Попробуйте ещё раз.")
    reservations = Reservation.objects.filter(user=request.user).select_related(
        "restaurant", "table"
    )
    return render(request, "bookings/profile.html", {"reservations": reservations})


@login_required
def edit_reservation(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk, user=request.user)
    if reservation.status != Reservation.Status.PENDING:
        messages.error(request, "Изменить можно только ожидающую заявку.")
        return redirect("profile")
    duration_minutes = int(
        (
            datetime.combine(reservation.date, reservation.end_time)
            - datetime.combine(reservation.date, reservation.start_time)
        ).total_seconds()
        // 60
    )
    initial = {
        "date": reservation.date,
        "start_time": reservation.start_time,
        "duration_minutes": str(duration_minutes),
        "guests_count": reservation.guests_count,
        "phone": reservation.phone,
        "comment": reservation.comment,
    }
    form = ReservationForm(
        request.POST or None,
        initial=initial,
        opening_time=reservation.restaurant.opening_time,
        closing_time=reservation.restaurant.closing_time,
    )
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        reservation.date = data["date"]
        reservation.start_time = data["start_time"]
        reservation.end_time = data["end_time"]
        reservation.guests_count = data["guests_count"]
        reservation.phone = data["phone"]
        reservation.comment = data["comment"]
        try:
            reservation.full_clean()
            reservation.save()
        except ValidationError as error:
            for message in error.messages:
                form.add_error(None, message)
        else:
            messages.success(request, "Заявка обновлена.")
            return redirect("profile")
    return render(
        request,
        "bookings/reservation.html",
        {"restaurant": reservation.restaurant, "form": form, "editing": True},
    )


@login_required
def cancel_reservation(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk, user=request.user)
    if request.method == "POST" and reservation.status in (
        Reservation.Status.PENDING,
        Reservation.Status.CONFIRMED,
    ):
        reservation.status = Reservation.Status.CANCELLED
        reservation.save(update_fields=["status"])
        messages.success(request, "Заявка отменена.")
    return redirect("profile")


@role_required(BOOKING_ADMIN)
def booking_manage_list(request):
    reservations = Reservation.objects.select_related(
        "user", "restaurant", "table"
    ).order_by("date", "start_time")
    return render(
        request,
        "bookings/manage_list.html",
        {"reservations": reservations},
    )


@role_required(BOOKING_ADMIN)
def booking_manage_create(request):
    form = StaffReservationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        reservation = form.save()
        messages.success(request, f"Бронирование №{reservation.pk} добавлено.")
        return redirect("booking_manage_list")
    return render(
        request,
        "bookings/manage_form.html",
        {"form": form, "title": "Добавить бронирование"},
    )


@role_required(BOOKING_ADMIN)
def booking_manage_action(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk)
    if request.method != "POST":
        return redirect("booking_manage_list")
    action = request.POST.get("action")
    if action == "assign_table":
        table = get_object_or_404(
            Table,
            pk=request.POST.get("table_id"),
            restaurant=reservation.restaurant,
            is_active=True,
        )
        reservation.table = table
        try:
            reservation.full_clean()
            reservation.save(update_fields=["table"])
            messages.success(request, "Столик назначен заявке.")
        except ValidationError as error:
            messages.error(request, "; ".join(error.messages))
    elif action == "confirm":
        if not reservation.table_id:
            messages.error(request, "Сначала назначьте столик.")
        else:
            reservation.status = Reservation.Status.CONFIRMED
            try:
                reservation.full_clean()
                reservation.save(update_fields=["status"])
                messages.success(request, "Бронирование подтверждено.")
            except ValidationError as error:
                messages.error(request, "; ".join(error.messages))
    elif action == "cancel":
        reservation.status = Reservation.Status.CANCELLED
        reservation.save(update_fields=["status"])
        messages.success(request, "Бронирование отменено.")
    elif action == "delete":
        reservation.delete()
        messages.success(request, "Бронирование удалено.")
    return redirect("booking_manage_list")
