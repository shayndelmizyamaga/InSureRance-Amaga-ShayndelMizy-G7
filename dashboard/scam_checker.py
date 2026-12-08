from django import forms
from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from accounts.permissions import student_required


class ScamChecklistForm(forms.Form):
    signs = forms.MultipleChoiceField(
        label="Select all warning signs you noticed",
        choices=[
            ("pressure", "The seller pressures me to pay immediately."),
            ("documents", "The seller refuses to share written policy terms."),
            ("identity", "I cannot verify the seller or insurer through official channels."),
            ("payment", "The seller asks me to pay through an unverified account."),
            ("secret", "The seller asks for a password, PIN, or one-time code."),
        ],
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )

    def risk(self):
        signs = self.cleaned_data["signs"]
        if "secret" in signs or len(signs) >= 3:
            return "High risk", "Pause the transaction. Keep passwords and codes private and verify the offer using an official contact."
        if signs:
            return "Moderate risk", "Check the seller, written terms, and payment instructions before going ahead."
        return "Low risk", "You selected no warning signs. Verify the seller and read the written policy terms before paying."


@student_required
@require_http_methods(["GET", "POST"])
def scam_checker(request):
    form = ScamChecklistForm(request.POST if request.method == "POST" else None)
    result = form.risk() if request.method == "POST" and form.is_valid() else None
    return render(request, "dashboard/scam_checker.html", {"form": form, "result": result})
