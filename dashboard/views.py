
from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    UserPassesTestMixin,
)
from django.views.generic import TemplateView
from django.shortcuts import redirect

from accounts.models import CustomUser
from lessons.models import Lesson, LessonProgress


class DashboardRedirectView(LoginRequiredMixin, TemplateView):

    def get(self, request, *args, **kwargs):
        if request.user.role == CustomUser.Role.ADMIN:
            return redirect("admin_dashboard")

        return redirect("user_dashboard")


class UserDashboardView(
    LoginRequiredMixin,
    UserPassesTestMixin,
    TemplateView
):
    template_name = "dashboard/user_dashboard.html"

    def test_func(self):
        return (
            self.request.user.role == CustomUser.Role.USER
            and not self.request.user.is_superuser
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # EXISTING ACCOUNT STATISTICS
        context["member_count"] = CustomUser.objects.count()

        # STUDENT LEARNING PROGRESS
        total_lessons = Lesson.objects.count()

        completed_lessons = LessonProgress.objects.filter(
            user=self.request.user,
            completed=True
        ).count()

        progress_percentage = (
            round((completed_lessons / total_lessons) * 100)
            if total_lessons > 0 else 0
        )

        context["total_lessons"] = total_lessons
        context["completed_lessons"] = completed_lessons
        context["progress_percentage"] = progress_percentage

        return context


class AdminDashboardView(
    LoginRequiredMixin,
    UserPassesTestMixin,
    TemplateView
):
    template_name = "dashboard/admin_dashboard.html"

    def test_func(self):
        return self.request.user.role == CustomUser.Role.ADMIN

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["member_count"] = CustomUser.objects.count()

        context["user_count"] = CustomUser.objects.filter(
            role=CustomUser.Role.USER
        ).count()

        return context
