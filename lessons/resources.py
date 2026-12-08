from django import forms
from django.contrib.auth.decorators import login_required
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.decorators.http import require_GET
from django.views.generic import CreateView, ListView, UpdateView

from .models import InsuranceResource
from .views import AdminRequiredMixin


class ResourceForm(forms.ModelForm):
    class Meta:
        model = InsuranceResource
        fields = ["title", "category", "content", "url", "is_published"]
        widgets = {"content": forms.Textarea(attrs={"rows": 5})}

    def clean(self):
        cleaned = super().clean()
        if (cleaned.get("category") == InsuranceResource.Category.LINKS
                and "url" in cleaned and not cleaned["url"]):
            self.add_error("url", "Enter a link for this resource.")
        return cleaned


@login_required
@require_GET
def insurance_corner(request):
    published = list(InsuranceResource.objects.filter(is_published=True))
    sections = [
        (label, [resource for resource in published if resource.category == category])
        for category, label in InsuranceResource.Category.choices
    ]
    return render(request, "lessons/insurance_corner.html", {"sections": sections})


class ManageResourcesView(AdminRequiredMixin, ListView):
    model = InsuranceResource
    context_object_name = "resources"
    template_name = "lessons/manage_resources.html"


class ResourceCreateView(AdminRequiredMixin, SuccessMessageMixin, CreateView):
    model = InsuranceResource
    form_class = ResourceForm
    template_name = "lessons/resource_form.html"
    success_url = reverse_lazy("manage_resources")
    success_message = "Resource added."


class ResourceUpdateView(AdminRequiredMixin, SuccessMessageMixin, UpdateView):
    model = InsuranceResource
    form_class = ResourceForm
    template_name = "lessons/resource_form.html"
    success_url = reverse_lazy("manage_resources")
    success_message = "Resource updated."
