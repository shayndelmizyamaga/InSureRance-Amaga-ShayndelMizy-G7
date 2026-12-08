from django import forms
from django.forms import inlineformset_factory
from django.utils.crypto import constant_time_compare, salted_hmac

from .models import Question, Quiz


class QuizCreateForm(forms.ModelForm):
    class Meta:
        model = Quiz
        fields = ["title", "kind", "lesson"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["kind"].choices = [
            (Quiz.Kind.LESSON, Quiz.Kind.LESSON.label),
            (Quiz.Kind.SCENARIO, Quiz.Kind.SCENARIO.label),
        ]
        self.fields["lesson"].required = True
        self.fields["lesson"].queryset = self.fields["lesson"].queryset.order_by("title")


class QuizTitleForm(forms.ModelForm):
    class Meta:
        model = Quiz
        fields = ["title"]


class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = ["prompt", "option_a", "option_b", "option_c", "correct_answer", "explanation"]
        widgets = {
            "prompt": forms.Textarea(attrs={"rows": 3}),
            "explanation": forms.Textarea(attrs={"rows": 2}),
        }

    def clean(self):
        cleaned = super().clean()
        options = [cleaned.get(f"option_{key}") for key in Question.Answer.values]
        if all(options) and len({option.casefold() for option in options}) != len(options):
            raise forms.ValidationError("Enter three different answer choices.")
        return cleaned


QuestionFormSet = inlineformset_factory(
    Quiz, Question, form=QuestionForm, min_num=1, validate_min=True,
    max_num=10, validate_max=True, extra=2, can_delete=True, can_delete_extra=False,
)


class QuizAnswerForm(forms.Form):
    revision = forms.CharField(widget=forms.HiddenInput)

    def __init__(self, *args, questions, **kwargs):
        super().__init__(*args, **kwargs)
        self.questions = questions
        # Reject stale submissions if a question was changed while the quiz was open.
        revision_data = [
            (q.pk, q.prompt, q.options, q.correct_answer, q.explanation) for q in questions
        ]
        self.revision = salted_hmac("lessons.quiz_revision", repr(revision_data)).hexdigest()
        self.initial["revision"] = self.revision
        for question in questions:
            self.fields[f"question_{question.pk}"] = forms.ChoiceField(
                label=question.prompt, choices=question.options.items(), widget=forms.RadioSelect
            )

    def clean(self):
        cleaned = super().clean()
        if not constant_time_compare(cleaned.get("revision", ""), self.revision):
            self.add_error(None, "The questions changed. Return to Assessments and reopen this activity.")
        return cleaned

    def feedback(self):
        answers = []
        for question in self.questions:
            selected = self.cleaned_data[f"question_{question.pk}"]
            answers.append({
                "prompt": question.prompt,
                "selected": question.options[selected],
                "correct": question.options[question.correct_answer],
                "is_correct": selected == question.correct_answer,
                "explanation": question.explanation,
            })
        return answers
