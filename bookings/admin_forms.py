from datetime import datetime, timedelta

from django import forms
from django.utils import timezone

from restaurants.models import Table

from .forms import DURATION_CHOICES
from .models import Reservation


class StaffReservationForm(forms.ModelForm):
    phone = forms.CharField(
        label="Телефон для связи",
        max_length=20,
        widget=forms.TextInput(
            attrs={"type": "tel", "placeholder": "+7 999 000-00-00"}
        ),
    )
    duration_minutes = forms.ChoiceField(
        label="Длительность", choices=DURATION_CHOICES, initial="120"
    )

    class Meta:
        model = Reservation
        fields = (
            "user",
            "restaurant",
            "table",
            "date",
            "start_time",
            "guests_count",
            "phone",
            "comment",
        )
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
            "start_time": forms.TimeInput(attrs={"type": "time"}),
            "comment": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"
        self.fields["table"].queryset = Table.objects.filter(is_active=True)
        self.fields["table"].required = False
        self.fields["date"].widget.attrs["min"] = (
            timezone.localdate() + timedelta(days=1)
        ).isoformat()
        if self.instance.pk:
            minutes = int(
                (
                    datetime.combine(self.instance.date, self.instance.end_time)
                    - datetime.combine(self.instance.date, self.instance.start_time)
                ).total_seconds()
                // 60
            )
            self.initial.setdefault("duration_minutes", str(minutes))

    def clean(self):
        cleaned_data = super().clean()
        booking_date = cleaned_data.get("date")
        start_time = cleaned_data.get("start_time")
        duration = cleaned_data.get("duration_minutes")
        if booking_date and booking_date <= timezone.localdate():
            self.add_error("date", "Выберите дату начиная с завтрашнего дня.")
        if booking_date and start_time and duration:
            end = datetime.combine(booking_date, start_time) + timedelta(
                minutes=int(duration)
            )
            restaurant = cleaned_data.get("restaurant")
            outside_hours = restaurant and (
                start_time < restaurant.opening_time
                or end.time() > restaurant.closing_time
            )
            if end.date() != booking_date or outside_hours:
                self.add_error(
                    "start_time",
                    "Выберите время в графике работы выбранного ресторана.",
                )
            else:
                self.instance.end_time = end.time()
        restaurant = cleaned_data.get("restaurant")
        table = cleaned_data.get("table")
        if table and restaurant and table.restaurant_id != restaurant.pk:
            self.add_error("table", "Выберите столик из этого ресторана.")
        return cleaned_data
