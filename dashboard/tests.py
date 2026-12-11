from datetime import timedelta

from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import CustomUser
from lessons.models import Lesson, LessonProgress, Quiz, QuizAttempt


class PublicHomepageTests(SimpleTestCase):
    def test_homepage_is_public_and_lessons_still_require_login(self):
        response = self.client.get(reverse("dashboard"))
        self.assertTemplateUsed(response, "dashboard/home.html")
        self.assertContains(response, "Understand insurance.")
        self.assertContains(response, reverse("signup"))
        lessons = reverse("lesson_list")
        self.assertRedirects(
            self.client.get(lessons),
            f"{reverse('login')}?next={lessons}",
        )


class DashboardAnalyticsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = CustomUser.objects.create_user("admin", email="admin@example.test", role="ADMIN")
        cls.student = CustomUser.objects.create_user("student", email="student@example.test")
        cls.other = CustomUser.objects.create_user("other", email="other@example.test")
        cls.lesson = Lesson.objects.create(title="A lesson", content="Lesson text")
        cls.lesson_count = Lesson.objects.count()

    def test_student_progress_and_unweighted_average(self):
        self.client.force_login(self.student)
        dashboard = reverse("user_dashboard")
        complete = reverse("mark_lesson_completed", args=[self.lesson.pk])
        self.client.post(complete)
        self.client.post(complete)
        check = Quiz.objects.get(kind=Quiz.Kind.CHECK)
        self.add_attempt(self.student, check, "pre", 0, 4)
        self.add_attempt(self.student, check, "post", 3, 4)
        practice = Quiz.objects.create(lesson=self.lesson, kind=Quiz.Kind.LESSON, title="Quick check")
        self.add_attempt(self.student, practice, "practice", 1, 1)
        self.add_attempt(self.other, check, "pre", 4, 4)

        response = self.client.get(dashboard)
        self.assertEqual(response.context["completed_lessons"], 1)
        self.assertEqual(response.context["total_lessons"], self.lesson_count)
        self.assertEqual(response.context["progress_percentage"], round(100 / self.lesson_count))
        self.assertEqual(response.context["quiz_count"], 3)
        self.assertAlmostEqual(response.context["average_score"], 58.3333, places=3)
        self.assertEqual(response.context["pre_score"], 0)
        self.assertEqual(response.context["post_score"], 75)
        self.assertNotContains(response, "Learning points")
        self.assertNotContains(response, "My badges")

    def test_dashboards_show_pending_scores_without_attempts(self):
        for user, dashboard in (
            (self.student, "user_dashboard"),
            (self.admin, "admin_dashboard"),
        ):
            with self.subTest(dashboard=dashboard):
                self.client.force_login(user)
                response = self.client.get(reverse(dashboard))
                self.assertContains(response, "No results yet")
                self.assertEqual(response.context["quiz_count"], 0)
                self.assertNotContains(response, "assessment-bars")
                for key in ("average_score", "pre_score", "post_score"):
                    self.assertIsNone(response.context[key])

    def test_zero_percent_is_a_result_on_both_dashboards(self):
        check = Quiz.objects.get(kind=Quiz.Kind.CHECK)
        self.add_attempt(self.student, check, "pre", 0, 4)
        for user, dashboard in (
            (self.student, "user_dashboard"),
            (self.admin, "admin_dashboard"),
        ):
            with self.subTest(dashboard=dashboard):
                self.client.force_login(user)
                response = self.client.get(reverse(dashboard))
                self.assertContains(response, "0.0%")
                self.assertNotContains(response, "No results yet")
                self.assertEqual(response.context["average_score"], 0)
                self.assertEqual(response.context["pre_score"], 0)
                self.assertIsNone(response.context["post_score"])

    def test_admin_stats_use_student_data_and_possible_lesson_completions(self):
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(reverse("admin_dashboard")).status_code, 403)
        self.client.post(reverse("mark_lesson_completed", args=[self.lesson.pk]))
        check = Quiz.objects.get(kind=Quiz.Kind.CHECK)
        self.add_attempt(self.student, check, "pre", 2, 4)
        self.add_attempt(self.other, check, "pre", 3, 4)

        self.client.force_login(self.admin)
        response = self.client.get(reverse("admin_dashboard"))
        self.assertEqual(response.context["user_count"], 2)
        self.assertEqual(response.context["total_lessons"], self.lesson_count)
        self.assertEqual(response.context["quiz_count"], 2)
        self.assertEqual(response.context["average_score"], 62.5)
        self.assertEqual(response.context["possible_completions"], 2 * self.lesson_count)
        self.assertEqual(response.context["progress_percentage"], round(100 / (2 * self.lesson_count)))
        self.assertIsNone(response.context["post_score"])
        self.assertContains(response, reverse("insurance_corner"))
        self.assertNotContains(response, reverse("manage_resources"))

    def test_admin_charts_and_activity_use_saved_student_records(self):
        now = timezone.now()
        check = Quiz.objects.get(kind=Quiz.Kind.CHECK)
        pre = self.add_attempt(self.student, check, "pre", 0, 4)
        post = self.add_attempt(self.student, check, "post", 3, 4)
        practice = Quiz.objects.create(lesson=self.lesson, kind=Quiz.Kind.SCENARIO, title="Storage scenario")
        self.add_attempt(self.admin, practice, "practice", 1, 1)
        self.add_attempt(self.other, practice, "practice", 1, 1)
        QuizAttempt.objects.filter(pk=pre.pk).update(submitted_at=now - timedelta(days=2))
        QuizAttempt.objects.filter(pk=post.pk).update(submitted_at=now - timedelta(days=1))
        LessonProgress.objects.create(user=self.student, lesson=self.lesson, completed=True, completed_at=now)

        self.client.force_login(self.admin)
        response = self.client.get(reverse("admin_dashboard"))
        self.assertEqual([count for _, count, _ in response.context["assessment_bars"]], [1, 1, 1])
        self.assertEqual(response.context["assessment_chart_max"], 1)
        self.assertEqual(response.context["remaining_completions"], 2 * self.lesson_count - 1)
        activity = response.context["recent_activity"]
        self.assertEqual(len(activity), 4)
        self.assertNotIn(self.admin, [item["student"] for item in activity])
        self.assertEqual([item["date"] for item in activity], sorted((item["date"] for item in activity), reverse=True))
        self.assertContains(response, "Lesson completed")
        self.assertContains(response, "Post-test submitted")

    def test_superuser_can_open_admin_dashboard_with_default_role(self):
        superuser = CustomUser.objects.create_user(
            "superuser", email="superuser@example.test", is_staff=True, is_superuser=True
        )
        self.client.force_login(superuser)
        self.assertRedirects(self.client.get(reverse("dashboard")), reverse("admin_dashboard"))

    def add_attempt(self, user, quiz, stage, correct, total):
        return QuizAttempt.objects.create(
            user=user, quiz=quiz, title=quiz.title, stage=stage,
            correct_count=correct, question_count=total, feedback=[],
        )
