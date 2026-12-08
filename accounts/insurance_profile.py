from django import forms
from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .models import InsuranceProfile
from .permissions import student_required


class InsuranceProfileForm(forms.Form):
    responsibilities = forms.TypedChoiceField(
        label="Who relies on you to help pay regular expenses?",
        choices=[(0, "Only me"), (1, "I share some household expenses"), (2, "Someone depends on my support")],
        coerce=int,
        widget=forms.RadioSelect,
    )
    expenses = forms.TypedChoiceField(
        label="How would an unexpected expense affect your budget?",
        choices=[(0, "I could usually cover it"), (1, "I would need to adjust my budget"), (2, "I would struggle to cover it")],
        coerce=int,
        widget=forms.RadioSelect,
    )
    priorities = forms.TypedChoiceField(
        label="What would you like to learn about first?",
        choices=[(0, "Basic insurance terms"), (1, "Coverage for one main concern"), (2, "How different types of coverage fit together")],
        coerce=int,
        widget=forms.RadioSelect,
    )


@student_required
@require_http_methods(["GET", "POST"])
def insurance_profile(request):
    form = InsuranceProfileForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        InsuranceProfile.objects.update_or_create(
            user=request.user, defaults={"score": sum(form.cleaned_data.values())}
        )
        messages.success(request, "Your insurance profile has been saved.")
        return redirect("insurance_profile")

    profile = InsuranceProfile.objects.filter(user=request.user).first()
    return render(request, "accounts/insurance_profile.html", {"form": form, "profile": profile})
