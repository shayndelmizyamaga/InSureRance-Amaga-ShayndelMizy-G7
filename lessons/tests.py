
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .forms import LessonForm
from .models import Lesson, LessonProgress


User = get_user_model()


class LessonHardeningTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_user(
            username="pd3_admin",
            email="pd3_admin@example.com",
            password="TestPass123!",
            role="ADMIN",
        )

        cls.student = User.objects.create_user(
            username="pd3_student",
            email="pd3_student@example.com",
            password="TestPass123!",
            role="USER",
        )

        cls.other_student = User.objects.create_user(
            username="pd3_other",
            email="pd3_other@example.com",
            password="TestPass123!",
            role="USER",
        )

        cls.lesson = Lesson.objects.create(
            title="Insurance Basics",
            content="An introductory lesson about insurance.",
            created_by=cls.admin,
        )

    def test_01_valid_lesson_form(self):
        form = LessonForm(data={
            "title": "Health Insurance",
            "content": "This explains insurance coverage.",
        })
        self.assertTrue(form.is_valid())

    def test_02_invalid_blank_title(self):
        form = LessonForm(data={
            "title": "   ",
            "content": "Valid content.",
        })
        self.assertFalse(form.is_valid())

    def test_03_invalid_blank_content(self):
        form = LessonForm(data={
            "title": "Valid title",
            "content": "   ",
        })
        self.assertFalse(form.is_valid())

    def test_04_lessons_require_login(self):
        response = self.client.get(reverse("lesson_list"))
        self.assertEqual(response.status_code, 302)

    def test_05_student_cannot_manage_lessons(self):
        self.client.force_login(self.student)
        response = self.client.get(
            reverse("admin_lesson_list")
        )
        self.assertEqual(response.status_code, 403)

    def test_06_admin_can_manage_lessons(self):
        self.client.force_login(self.admin)
        response = self.client.get(
            reverse("admin_lesson_list")
        )
        self.assertEqual(response.status_code, 200)

    def test_07_invalid_lesson_id_returns_404(self):
        self.client.force_login(self.student)
        response = self.client.get(
            reverse("lesson_detail", args=[999999])
        )
        self.assertEqual(response.status_code, 404)

    def test_08_student_can_complete_lesson(self):
        self.client.force_login(self.student)
        response = self.client.post(
            reverse(
                "mark_lesson_completed",
                args=[self.lesson.pk],
            )
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            LessonProgress.objects.filter(
                user=self.student,
                lesson=self.lesson,
                completed=True,
                completed_at__isnull=False,
            ).exists()
        )

    def test_09_duplicate_completion_prevented(self):
        self.client.force_login(self.student)
        url = reverse(
            "mark_lesson_completed",
            args=[self.lesson.pk],
        )

        self.client.post(url)
        self.client.post(url)

        self.assertEqual(
            LessonProgress.objects.filter(
                user=self.student,
                lesson=self.lesson,
            ).count(),
            1,
        )

    def test_10_other_students_progress_unchanged(self):
        LessonProgress.objects.create(
            user=self.other_student,
            lesson=self.lesson,
            completed=False,
        )

        self.client.force_login(self.student)
        self.client.post(
            reverse(
                "mark_lesson_completed",
                args=[self.lesson.pk],
            )
        )

        other_progress = LessonProgress.objects.get(
            user=self.other_student,
            lesson=self.lesson,
        )

        self.assertFalse(other_progress.completed)
        self.assertIsNone(other_progress.completed_at)

    def test_11_completion_rejects_get(self):
        self.client.force_login(self.student)
        response = self.client.get(
            reverse(
                "mark_lesson_completed",
                args=[self.lesson.pk],
            )
        )

        self.assertEqual(response.status_code, 405)
        self.assertFalse(
            LessonProgress.objects.filter(
                user=self.student,
                lesson=self.lesson,
            ).exists()
        )
