from datetime import datetime, time, timedelta

from django import forms
from django.utils import timezone

DURATION_CHOICES = (
    ("60", "1 час"),
    ("90", "1 час 30 минут"),
    ("120", "2 часа"),
    ("150", "2 часа 30 минут"),
    ("180", "3 часа"),
    ("210", "3 часа 30 минут"),
    ("240", "4 часа"),
)


class ReservationForm(forms.Form):
    date = forms.DateField(
        label="Дата",
        widget=forms.DateInput(attrs={"type": "date"}),
        initial=lambda: timezone.localdate() + timedelta(days=1),
    )
    start_time = forms.TimeField(
        label="Время начала", widget=forms.TimeInput(attrs={"type": "time"})
    )
    duration_minutes = forms.ChoiceField(
        label="Длительность", choices=DURATION_CHOICES, initial="120"
    )
    guests_count = forms.IntegerField(label="Количество гостей", min_value=1)
    phone = forms.CharField(
        label="Телефон для связи",
        max_length=20,
        widget=forms.TextInput(
            attrs={"type": "tel", "placeholder": "+7 999 000-00-00"}
        ),
    )
    comment = forms.CharField(
        label="Комментарий",
        required=False,
        widget=forms.Textarea(attrs={"rows": 3}),
    )

    def __init__(self, *args, opening_time=None, closing_time=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.opening_time = opening_time or time(10, 0)
        self.closing_time = closing_time or time(23, 0)
        minimum_date = timezone.localdate() + timedelta(days=1)
        self.fields["date"].widget.attrs["min"] = minimum_date.isoformat()
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"
        duration = int(self["duration_minutes"].value() or 120)
        closing_minutes = self.closing_time.hour * 60 + self.closing_time.minute
        latest_start = max(
            0,
            closing_minutes - duration,
        )
        self.fields["start_time"].widget.attrs.update(
            {
                "min": self.opening_time.strftime("%H:%M"),
                "max": f"{latest_start // 60:02d}:{latest_start % 60:02d}",
                "data-opening-time": self.opening_time.strftime("%H:%M"),
                "data-closing-time": self.closing_time.strftime("%H:%M"),
            }
        )

    def clean_date(self):
        value = self.cleaned_data["date"]
        if value <= timezone.localdate():
            raise forms.ValidationError("Выберите дату начиная с завтрашнего дня.")
        return value

    def clean(self):
        cleaned_data = super().clean()
        date_value = cleaned_data.get("date")
        start_time = cleaned_data.get("start_time")
        duration = cleaned_data.get("duration_minutes")
        if date_value and start_time and duration:
            end = datetime.combine(date_value, start_time) + timedelta(
                minutes=int(duration)
            )
            if (
                end.date() != date_value
                or start_time < self.opening_time
                or end.time() > self.closing_time
            ):
                self.add_error(
                    "start_time",
                    "Выберите время в графике ресторана: "
                    f"{self.opening_time:%H:%M}–{self.closing_time:%H:%M}.",
                )
            else:
                cleaned_data["end_time"] = end.time()
        return cleaned_data
