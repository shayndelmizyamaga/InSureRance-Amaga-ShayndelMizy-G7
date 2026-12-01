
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
        title = self.cleaned_data["title"].strip()

        if not title:
            raise forms.ValidationError(
                "Lesson title is required."
            )

        return title

    def clean_content(self):
        content = self.cleaned_data["content"].strip()

        if not content:
            raise forms.ValidationError(
                "Lesson content is required."
            )

        return content
