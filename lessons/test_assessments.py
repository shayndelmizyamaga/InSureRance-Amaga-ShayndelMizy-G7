from django.test import Client, TestCase
from django.urls import reverse

from accounts.models import CustomUser

from .models import Lesson, Question, Quiz, QuizAttempt


class AssessmentTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.student = CustomUser.objects.create_user("student", email="student@example.test")
        cls.other = CustomUser.objects.create_user("other", email="other@example.test")
        cls.admin = CustomUser.objects.create_user(
            "course-admin", email="admin@example.test", role=CustomUser.Role.ADMIN
        )
        cls.lesson = Lesson.objects.create(title="Premiums", content="Lesson text")
        cls.quiz = Quiz.objects.create(
            title="Paying for a policy", kind=Quiz.Kind.SCENARIO, lesson=cls.lesson
        )
        cls.question = Question.objects.create(
            quiz=cls.quiz, prompt="Which payment buys coverage?",
            option_a="Premium", option_b="Claim", option_c="Benefit", correct_answer="a",
            explanation="Premiums pay for coverage.",
        )

    def answers(self, url, quiz, choice):
        form = self.client.get(url).context["form"]
        return {
            "revision": form["revision"].value(),
            **{f"question_{q.pk}": choice for q in quiz.questions.all()},
        }

    def test_admin_can_create_lesson_quiz_and_student_cannot(self):
        url = reverse("assessment_create")
        self.client.force_login(self.student)
        self.assertEqual(self.client.post(url).status_code, 403)
        self.client.force_login(self.admin)
        self.assertContains(self.client.get(url), "Question 1")
        data = {
            "title": "Premiums quiz", "kind": "lesson", "lesson": self.lesson.pk,
            "questions-TOTAL_FORMS": 3, "questions-INITIAL_FORMS": 0,
            "questions-0-prompt": "Which answer is an insurance premium?",
            "questions-0-option_a": "Policy fee", "questions-0-option_b": "Claim",
            "questions-0-option_c": "Benefit", "questions-0-correct_answer": "a",
            "questions-0-explanation": "A premium pays for coverage.",
        }
        self.assertRedirects(self.client.post(url, data), reverse("manage_assessments"))
        quiz = Quiz.objects.get(title="Premiums quiz")
        self.assertEqual(quiz.questions.count(), 1)

    def test_scenario_grades_once_and_results_are_private(self):
        url = reverse("take_quiz", args=[self.quiz.pk, "practice"])
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(self.student)
        answers = self.answers(url, self.quiz, "b")
        self.assertContains(self.client.post(url, answers | {f"question_{self.question.pk}": "x"}),
                            "Select a valid choice")
        self.assertFalse(QuizAttempt.objects.exists())
        response = self.client.post(url, answers, follow=True)
        self.assertContains(response, "Premiums pay for coverage.")
        attempt = QuizAttempt.objects.get()
        self.assertEqual((attempt.correct_count, attempt.question_count), (0, 1))
        self.client.post(url, answers | {f"question_{self.question.pk}": "a"})
        self.assertEqual(QuizAttempt.objects.count(), 1)
        self.assertContains(self.client.get(reverse("lesson_detail", args=[self.lesson.pk])), self.quiz.title)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(reverse("quiz_result", args=[attempt.pk])).status_code, 404)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(url).status_code, 403)

    def test_stale_form_and_missing_csrf_cannot_submit(self):
        self.client = Client(enforce_csrf_checks=True)
        self.client.force_login(self.student)
        url = reverse("take_quiz", args=[self.quiz.pk, "practice"])
        answers = self.answers(url, self.quiz, "a")
        self.assertEqual(self.client.post(url, answers).status_code, 403)
        Question.objects.filter(pk=self.question.pk).update(option_a="First premium")
        csrf_token = self.client.cookies["csrftoken"].value
        response = self.client.post(url, answers, headers={"X-CSRFToken": csrf_token})
        self.assertContains(response, "The questions changed.")
        self.assertFalse(QuizAttempt.objects.exists())

    def test_pre_and_post_use_the_same_questions_and_save_separately(self):
        self.client.force_login(self.student)
        quiz = Quiz.objects.get(kind=Quiz.Kind.CHECK)
        pre = reverse("take_quiz", args=[quiz.pk, "pre"])
        post = reverse("take_quiz", args=[quiz.pk, "post"])
        self.assertRedirects(self.client.get(post), reverse("assessment_list"))
        answers = self.answers(pre, quiz, "a")
        pre_result = self.client.post(pre, answers, follow=True)
        self.assertNotContains(pre_result, "Answer feedback")
        answers = self.answers(post, quiz, "a")
        answers.update({f"question_{q.pk}": q.correct_answer for q in quiz.questions.all()})
        self.assertContains(self.client.post(post, answers, follow=True), "Answer feedback")
        self.assertContains(self.client.get(pre_result.redirect_chain[-1][0]), "Answer feedback")
        self.assertEqual(QuizAttempt.objects.get(stage="post").percentage, 100)
        self.assertEqual(QuizAttempt.objects.filter(user=self.student).count(), 2)
