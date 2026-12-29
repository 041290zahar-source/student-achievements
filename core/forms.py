from django import forms
from django.utils import timezone

from .models import Achievement


# Поля формы добавления достижения.
class AchievementForm(forms.ModelForm):
    class Meta:
        model = Achievement
        fields = ["title", "category", "level", "event_date", "description", "file"]
        widgets = {
            "event_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "description": forms.Textarea(attrs={"rows": 3}),
            "file": forms.FileInput(),
        }

    def clean_event_date(self):
        date = self.cleaned_data["event_date"]
        if date > timezone.localdate():
            raise forms.ValidationError("Дата не может быть в будущем.")
        return date


class PeriodForm(forms.Form):
    group = forms.IntegerField(required=False)
    date_from = forms.DateField(required=False)
    date_to = forms.DateField(required=False)
