from django import forms

from .models import Feedback


class FeedbackForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

    class Meta:
        model = Feedback
        fields = ("name", "email", "message")
        widgets = {"message": forms.Textarea(attrs={"rows": 4})}
