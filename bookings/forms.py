from django import forms
from django.utils import timezone

from restaurants.models import Table


class ReservationForm(forms.Form):
    date = forms.DateField(label="Дата", widget=forms.DateInput(attrs={"type": "date"}))
    start_time = forms.TimeField(
        label="Время", widget=forms.TimeInput(attrs={"type": "time"})
    )
    guests_count = forms.IntegerField(label="Количество гостей", min_value=1)
    table = forms.ModelChoiceField(queryset=Table.objects.none(), label="Столик")
    comment = forms.CharField(
        label="Пожелания",
        required=False,
        widget=forms.Textarea(attrs={"rows": 3}),
    )

    def __init__(self, *args, restaurant, **kwargs):
        super().__init__(*args, **kwargs)
        self.restaurant = restaurant
        self.fields["table"].queryset = restaurant.tables.filter(is_active=True)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")

    def clean_date(self):
        date = self.cleaned_data["date"]
        if date < timezone.localdate():
            raise forms.ValidationError("Выберите сегодняшнюю или будущую дату.")
        return date
