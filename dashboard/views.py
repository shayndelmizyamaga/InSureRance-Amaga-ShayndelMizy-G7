
from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    UserPassesTestMixin,
)
from django.db.models import Avg, Count, F, FloatField, Q
from django.db.models.functions import Cast
from django.views.generic import TemplateView
from django.shortcuts import redirect

from accounts.models import CustomUser
from lessons.models import Lesson, LessonProgress, QuizAttempt
from lessons.views import AdminRequiredMixin


def assessment_stats(attempts):
    percentage = 100 * Cast("correct_count", FloatField()) / F("question_count")
    return attempts.aggregate(
        quiz_count=Count("pk"),
        average_score=Avg(percentage),
        pre_score=Avg(percentage, filter=Q(stage=QuizAttempt.Stage.PRE)),
        post_score=Avg(percentage, filter=Q(stage=QuizAttempt.Stage.POST)),
    )


class DashboardRedirectView(LoginRequiredMixin, TemplateView):

    def get(self, request, *args, **kwargs):
        if request.user.is_superuser or request.user.role == CustomUser.Role.ADMIN:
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
        stats = assessment_stats(QuizAttempt.objects.filter(user=self.request.user))
        context.update(stats)
        context["points"] = 10 * completed_lessons + 5 * stats["quiz_count"]
        context["badges"] = [
            label for earned, label in (
                (completed_lessons > 0, "First Lesson"),
                (stats["quiz_count"] > 0, "First Assessment"),
                (stats["pre_score"] is not None and stats["post_score"] is not None, "Pre-test and Post-test Complete"),
            ) if earned
        ]

        return context


class AdminDashboardView(AdminRequiredMixin, TemplateView):
    template_name = "dashboard/admin_dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["member_count"] = CustomUser.objects.count()

        students = CustomUser.objects.filter(role=CustomUser.Role.USER, is_superuser=False)
        user_count = students.count()
        total_lessons = Lesson.objects.count()
        completed_enrollments = LessonProgress.objects.filter(user__in=students, completed=True).count()
        possible_completions = user_count * total_lessons
        context.update(
            user_count=user_count,
            total_lessons=total_lessons,
            completed_enrollments=completed_enrollments,
            possible_completions=possible_completions,
            progress_percentage=(
                round(100 * completed_enrollments / possible_completions)
                if possible_completions else 0
            ),
            **assessment_stats(QuizAttempt.objects.filter(user__in=students)),
        )

        return context
