from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import FeedbackForm
from .models import Restaurant


def home(request):
    restaurants = Restaurant.objects.filter(is_active=True).prefetch_related("services")
    return render(
        request,
        "restaurants/home.html",
        {"restaurants": restaurants, "feedback_form": FeedbackForm()},
    )


def restaurant_detail(request, pk):
    restaurant = get_object_or_404(
        Restaurant.objects.prefetch_related("services", "team_members", "tables"),
        pk=pk,
        is_active=True,
    )
    return render(request, "restaurants/detail.html", {"restaurant": restaurant})


def feedback(request):
    if request.method != "POST":
        return redirect("home")
    form = FeedbackForm(request.POST)
    if form.is_valid():
        form.save()
        messages.success(request, "Спасибо! Сообщение отправлено.")
    else:
        messages.error(request, "Проверьте заполнение формы обратной связи.")
    return redirect("home")
