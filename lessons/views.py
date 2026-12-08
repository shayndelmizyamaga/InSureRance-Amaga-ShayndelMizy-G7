
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
)

from .models import Lesson, LessonProgress
from .forms import LessonForm
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Prefetch


# STUDENT LESSON VIEWS

class LessonListView(LoginRequiredMixin, ListView):
    model = Lesson
    template_name = "lessons/lesson_list.html"
    context_object_name = "lessons"
    ordering = ["id"]


class LessonDetailView(LoginRequiredMixin, DetailView):
    model = Lesson
    template_name = "lessons/lesson_detail.html"
    context_object_name = "lesson"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["is_completed"] = LessonProgress.objects.filter(
            user=self.request.user,
            lesson=self.object,
            completed=True
        ).exists()
        if self.request.user.role == "USER" and not self.request.user.is_superuser:
            context["activities"] = self.object.quizzes.filter(questions__isnull=False).distinct()

        return context


# ADMIN ACCESS CHECK

# ADMIN ACCESS CHECK

class AdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        user = self.request.user

        return (
            user.is_authenticated
            and (
                user.is_superuser
                or getattr(user, "role", None) == "ADMIN"
            )
        )


# ADMIN LESSON MANAGEMENT

class AdminLessonListView(AdminRequiredMixin, ListView):
    model = Lesson
    template_name = "lessons/admin_lesson_list.html"
    context_object_name = "lessons"
    ordering = ["id"]

    def get_queryset(self):
        return Lesson.objects.select_related("created_by").order_by("id")




class LessonCreateView(AdminRequiredMixin, CreateView):
    model = Lesson
    form_class = LessonForm
    template_name = "lessons/lesson_form.html"
    success_url = reverse_lazy("admin_lesson_list")

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(
            self.request,
            "Insurance lesson created successfully!"
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(
            self.request,
            "Please correct the errors in the lesson form."
        )
        return super().form_invalid(form)


class LessonUpdateView(AdminRequiredMixin, UpdateView):
    model = Lesson
    form_class = LessonForm
    template_name = "lessons/lesson_form.html"
    success_url = reverse_lazy("admin_lesson_list")

    def form_valid(self, form):
        messages.success(
            self.request,
            "Insurance lesson updated successfully!"
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(
            self.request,
            "Please correct the errors in the lesson form."
        )
        return super().form_invalid(form)



class LessonDeleteView(AdminRequiredMixin, DeleteView):
    model = Lesson
    template_name = "lessons/lesson_confirm_delete.html"
    success_url = reverse_lazy("admin_lesson_list")

    def form_valid(self, form):
        response = super().form_valid(form)

        messages.success(
            self.request,
            "Insurance lesson deleted successfully!"
        )

        return response


# STUDENT LESSON PROGRESS
@login_required
@require_POST
def mark_lesson_completed(request, pk):
    if request.user.is_superuser or request.user.role != "USER":
        raise PermissionDenied

    lesson = get_object_or_404(Lesson, pk=pk)

    with transaction.atomic():
        progress, created = LessonProgress.objects.get_or_create(
            user=request.user,
            lesson=lesson,
            defaults={
                "completed": True,
                "completed_at": timezone.now(),
            }
        )

        newly_completed = created or not progress.completed

        if not created and not progress.completed:
            progress.completed = True
            progress.completed_at = timezone.now()
            progress.save(
                update_fields=["completed", "completed_at"]
            )

    if newly_completed:
        messages.success(
            request,
            "Lesson marked as completed!"
        )
    else:
        messages.info(
            request,
            "You have already completed this lesson."
        )

    return redirect("lesson_detail", pk=lesson.pk)
