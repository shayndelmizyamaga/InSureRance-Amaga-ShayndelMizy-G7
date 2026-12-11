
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


def assessment_stats(attempts, **additional_totals):
    percentage = 100 * Cast("correct_count", FloatField()) / F("question_count")
    return attempts.aggregate(
        quiz_count=Count("pk"),
        average_score=Avg(percentage),
        pre_score=Avg(percentage, filter=Q(stage=QuizAttempt.Stage.PRE)),
        post_score=Avg(percentage, filter=Q(stage=QuizAttempt.Stage.POST)),
        **additional_totals,
    )


def recent_learning_activity(completions, attempts):
    completed_lessons = [
        {
            "student": record.user,
            "label": "Lesson completed",
            "detail": record.lesson.title,
            "date": record.completed_at,
            "tone": "teal",
        }
        for record in completions.select_related("user", "lesson").order_by("-completed_at", "-pk")[:5]
    ]
    submitted_assessments = [
        {
            "student": attempt.user,
            "label": f"{attempt.get_stage_display()} submitted",
            "detail": attempt.title,
            "date": attempt.submitted_at,
            "tone": "blue",
        }
        for attempt in attempts.select_related("user").defer("feedback")[:5]
    ]
    return sorted(
        completed_lessons + submitted_assessments,
        key=lambda activity: activity["date"],
        reverse=True,
    )[:5]


class DashboardRedirectView(TemplateView):
    template_name = "dashboard/home.html"

    def get(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return super().get(request, *args, **kwargs)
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

        # STUDENT LEARNING PROGRESS
        total_lessons = Lesson.objects.count()

        completed_progress = LessonProgress.objects.filter(
            user=self.request.user,
            completed=True
        )
        completed_lessons = completed_progress.count()

        progress_percentage = (
            round((completed_lessons / total_lessons) * 100)
            if total_lessons > 0 else 0
        )

        context["total_lessons"] = total_lessons
        context["completed_lessons"] = completed_lessons
        context["remaining_lessons"] = total_lessons - completed_lessons
        context["progress_percentage"] = progress_percentage
        attempts = QuizAttempt.objects.filter(user=self.request.user)
        context.update(
            next_lesson=Lesson.objects.exclude(
                pk__in=completed_progress.values("lesson_id")
            ).order_by("pk").first(),
            recent_attempts=attempts[:3],
            **assessment_stats(attempts),
        )

        return context


class AdminDashboardView(AdminRequiredMixin, TemplateView):
    template_name = "dashboard/admin_dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["member_count"] = CustomUser.objects.count()

        students = CustomUser.objects.filter(role=CustomUser.Role.USER, is_superuser=False)
        user_count = students.count()
        total_lessons = Lesson.objects.count()
        completions = LessonProgress.objects.filter(user__in=students, completed=True)
        completed_enrollments = completions.count()
        possible_completions = user_count * total_lessons
        attempts = QuizAttempt.objects.filter(user__in=students)
        categories = (
            (QuizAttempt.Stage.PRE, "Pre-test", "amber"),
            (QuizAttempt.Stage.POST, "Post-test", "teal"),
            (QuizAttempt.Stage.PRACTICE, "Quizzes and scenarios", "blue"),
        )
        stats = assessment_stats(
            attempts,
            **{f"{stage}_count": Count("pk", filter=Q(stage=stage)) for stage, _, _ in categories},
        )
        assessment_bars = [
            (label, stats[f"{stage}_count"], tone) for stage, label, tone in categories
        ]
        context.update(
            user_count=user_count,
            total_lessons=total_lessons,
            completed_enrollments=completed_enrollments,
            possible_completions=possible_completions,
            remaining_completions=possible_completions - completed_enrollments,
            progress_percentage=(
                round(100 * completed_enrollments / possible_completions)
                if possible_completions else 0
            ),
            assessment_bars=assessment_bars,
            assessment_chart_max=max(count for _, count, _ in assessment_bars),
            recent_activity=recent_learning_activity(completions, attempts),
            **stats,
        )

        return context
