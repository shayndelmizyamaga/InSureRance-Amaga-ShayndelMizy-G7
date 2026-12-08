
from django.conf import settings
from django.core.validators import URLValidator
from django.db import models


class Lesson(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_lessons"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title



class LessonProgress(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE
    )

    completed = models.BooleanField(default=False)

    completed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "lesson"],
                name="unique_user_lesson_progress"
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(completed=True, completed_at__isnull=False)
                    | models.Q(completed=False, completed_at__isnull=True)
                ),
                name="valid_lesson_completion_state"
            ),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.lesson.title}"


class Quiz(models.Model):
    class Kind(models.TextChoices):
        LESSON = "lesson", "Lesson quiz"
        SCENARIO = "scenario", "Scenario"
        CHECK = "check", "Pre-test and post-test"

    title = models.CharField(max_length=200)
    kind = models.CharField(max_length=12, choices=Kind)
    lesson = models.ForeignKey(
        Lesson, on_delete=models.CASCADE, related_name="quizzes", null=True, blank=True
    )

    class Meta:
        ordering = ["kind", "title", "pk"]
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(kind="check", lesson__isnull=True)
                    | models.Q(kind__in=["lesson", "scenario"], lesson__isnull=False)
                ),
                name="quiz_kind_matches_lesson",
            ),
            models.UniqueConstraint(
                fields=["kind"], condition=models.Q(kind="check"), name="one_knowledge_check"
            ),
        ]

    def __str__(self):
        return self.title


class Question(models.Model):
    class Answer(models.TextChoices):
        A = "a", "A"
        B = "b", "B"
        C = "c", "C"

    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="questions")
    prompt = models.TextField(max_length=1000)
    option_a = models.CharField("Option A", max_length=250)
    option_b = models.CharField("Option B", max_length=250)
    option_c = models.CharField("Option C", max_length=250)
    correct_answer = models.CharField(max_length=1, choices=Answer)
    explanation = models.TextField(max_length=1000)

    class Meta:
        ordering = ["pk"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(correct_answer__in=["a", "b", "c"]),
                name="question_has_valid_correct_option",
            ),
        ]

    @property
    def options(self):
        return {"a": self.option_a, "b": self.option_b, "c": self.option_c}


class QuizAttempt(models.Model):
    class Stage(models.TextChoices):
        PRACTICE = "practice", "Practice"
        PRE = "pre", "Pre-test"
        POST = "post", "Post-test"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    quiz = models.ForeignKey(
        Quiz, on_delete=models.SET_NULL, related_name="attempts", null=True
    )
    title = models.CharField(max_length=200)
    stage = models.CharField(max_length=8, choices=Stage)
    correct_count = models.PositiveSmallIntegerField()
    question_count = models.PositiveSmallIntegerField()
    feedback = models.JSONField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-submitted_at", "-pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "quiz", "stage"], name="one_attempt_per_quiz_stage"
            ),
            models.CheckConstraint(
                condition=models.Q(
                    question_count__gt=0,
                    correct_count__lte=models.F("question_count"),
                ),
                name="valid_quiz_attempt_score",
            ),
            models.CheckConstraint(
                condition=models.Q(stage__in=["practice", "pre", "post"]),
                name="valid_quiz_attempt_stage",
            ),
        ]

    @property
    def percentage(self):
        return round(100 * self.correct_count / self.question_count, 1)


class InsuranceResource(models.Model):
    class Category(models.TextChoices):
        BASICS = "basics", "Insurance basics"
        TYPES = "types", "Common insurance types"
        LINKS = "links", "Helpful links"

    title = models.CharField(max_length=160)
    category = models.CharField(max_length=10, choices=Category)
    content = models.TextField(max_length=4000)
    url = models.URLField(
        "Resource link", blank=True, validators=[URLValidator(schemes=["http", "https"])]
    )
    is_published = models.BooleanField("Show in Insurance Corner", default=True)

    class Meta:
        ordering = ["title", "pk"]

    def __str__(self):
        return self.title
