
from django import forms
from .models import Lesson


class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ["title", "content"]

        widgets = {
            "title": forms.TextInput(
                attrs={
                    "placeholder": "Enter lesson title",
                    "maxlength": "200",
                }
            ),
            "content": forms.Textarea(
                attrs={
                    "placeholder": "Write the insurance lesson content here...",
                    "rows": 10,
                }
            ),
        }

    def clean_title(self):
        title = (self.cleaned_data.get("title") or "").strip()

        if not title:
            raise forms.ValidationError(
                "Lesson title is required."
            )

        if len(title) > 200:
            raise forms.ValidationError(
                "Lesson title must not exceed 200 characters."
            )

        return title

    def clean_content(self):
        content = (self.cleaned_data.get("content") or "").strip()

        if not content:
            raise forms.ValidationError(
                "Lesson content is required."
            )

        return content
