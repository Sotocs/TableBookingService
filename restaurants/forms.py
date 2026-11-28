from django import forms
from django.core.exceptions import ValidationError
from django.forms import BaseInlineFormSet, inlineformset_factory

from .models import Restaurant, Table


class RestaurantSiteForm(forms.ModelForm):
    class Meta:
        model = Restaurant
        fields = (
            "name",
            "description",
            "history",
            "mission",
            "values_text",
            "address",
            "phone",
            "email",
            "opening_time",
            "closing_time",
            "image",
            "interior_image",
            "interior_image_2",
            "interior_image_3",
            "is_active",
        )
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "history": forms.Textarea(attrs={"rows": 3}),
            "mission": forms.Textarea(attrs={"rows": 2}),
            "values_text": forms.Textarea(attrs={"rows": 2}),
            "opening_time": forms.TimeInput(attrs={"type": "time"}),
            "closing_time": forms.TimeInput(attrs={"type": "time"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"


class TableSiteForm(forms.ModelForm):
    class Meta:
        model = Table
        fields = ("number", "capacity", "is_active")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            self.fields["is_active"].initial = True


class ExistingTablesOnlyFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        expected_count = self.instance.tables.count() if self.instance.pk else 0
        if (
            self.initial_form_count() != expected_count
            or self.total_form_count() != expected_count
        ):
            raise ValidationError("Добавлять новые столики через эту панель нельзя.")


TableFormSet = inlineformset_factory(
    Restaurant,
    Table,
    fields=("number", "capacity", "is_active"),
    form=TableSiteForm,
    formset=ExistingTablesOnlyFormSet,
    extra=0,
    can_delete=True,
    widgets={
        "number": forms.NumberInput(attrs={"class": "form-control", "min": "1"}),
        "capacity": forms.NumberInput(attrs={"class": "form-control", "min": "1"}),
    },
)
