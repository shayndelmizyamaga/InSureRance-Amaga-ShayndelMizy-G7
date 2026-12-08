from django.contrib import messages
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from django.views.decorators.http import require_GET, require_http_methods

from accounts.permissions import student_required

from .assessment_forms import QuestionFormSet, QuizAnswerForm, QuizCreateForm, QuizTitleForm
from .models import Lesson, Quiz, QuizAttempt
from .views import AdminRequiredMixin


@student_required
@require_GET
def assessment_list(request):
    attempts = list(QuizAttempt.objects.filter(user=request.user))
    quizzes = Quiz.objects.select_related("lesson").filter(questions__isnull=False).distinct()
    return render(request, "lessons/assessment_list.html", {
        "quizzes": [quiz for quiz in quizzes if quiz.kind != Quiz.Kind.CHECK],
        "check": next((quiz for quiz in quizzes if quiz.kind == Quiz.Kind.CHECK), None),
        "attempts": attempts,
        "pre": next((attempt for attempt in attempts if attempt.stage == QuizAttempt.Stage.PRE), None),
        "post": next((attempt for attempt in attempts if attempt.stage == QuizAttempt.Stage.POST), None),
    })


@student_required
@require_http_methods(["GET", "POST"])
@transaction.atomic
def take_quiz(request, pk, stage):
    quizzes = Quiz.objects.select_for_update() if request.method == "POST" else Quiz.objects.all()
    quiz = get_object_or_404(quizzes, pk=pk)
    stages = [QuizAttempt.Stage.PRACTICE]
    if quiz.kind == Quiz.Kind.CHECK:
        stages = [QuizAttempt.Stage.PRE, QuizAttempt.Stage.POST]
    if stage not in stages:
        raise Http404

    attempts = QuizAttempt.objects.filter(user=request.user, quiz=quiz)
    existing = attempts.filter(stage=stage).first()
    if existing:
        return redirect("quiz_result", pk=existing.pk)
    if stage == QuizAttempt.Stage.POST and not attempts.filter(stage=QuizAttempt.Stage.PRE).exists():
        messages.info(request, "Complete the pre-test before taking the post-test.")
        return redirect("assessment_list")

    questions = list(quiz.questions.all())
    if not questions:
        raise Http404
    form = QuizAnswerForm(
        request.POST if request.method == "POST" else None, questions=questions
    )
    if request.method == "POST" and form.is_valid():
        feedback = form.feedback()
        title = quiz.title
        if stage != QuizAttempt.Stage.PRACTICE:
            title = QuizAttempt.Stage(stage).label
        attempt = QuizAttempt.objects.create(
            user=request.user,
            quiz=quiz,
            stage=stage,
            title=title,
            correct_count=sum(item["is_correct"] for item in feedback),
            question_count=len(feedback),
            feedback=feedback,
        )
        return redirect("quiz_result", pk=attempt.pk)
    return render(request, "lessons/quiz_take.html", {
        "form": form,
        "title": quiz.title if stage == QuizAttempt.Stage.PRACTICE else QuizAttempt.Stage(stage).label,
    })


@student_required
@require_GET
def quiz_result(request, pk):
    attempt = get_object_or_404(QuizAttempt, pk=pk, user=request.user)
    show_feedback = (
        attempt.stage != QuizAttempt.Stage.PRE
        or QuizAttempt.objects.filter(
            user=request.user, quiz=attempt.quiz, stage=QuizAttempt.Stage.POST
        ).exists()
    )
    return render(request, "lessons/quiz_result.html", {
        "attempt": attempt, "show_feedback": show_feedback,
    })


class ManageAssessmentsView(AdminRequiredMixin, View):
    def get(self, request):
        return render(request, "lessons/manage_assessments.html", {
            "quizzes": Quiz.objects.select_related("lesson"),
            "has_lessons": Lesson.objects.exists(),
        })


class EditAssessmentView(AdminRequiredMixin, View):
    def get(self, request, pk=None):
        return self.edit(request, pk)

    @transaction.atomic
    def post(self, request, pk=None):
        return self.edit(request, pk)

    def edit(self, request, pk):
        data = request.POST if request.method == "POST" else None
        quizzes = Quiz.objects.select_for_update() if data is not None else Quiz.objects.all()
        quiz = get_object_or_404(quizzes, pk=pk) if pk is not None else Quiz()
        if quiz.kind == Quiz.Kind.CHECK and quiz.attempts.exists():
            messages.info(request, "The pre-test and post-test use the same questions and are locked after the first submission.")
            return redirect("manage_assessments")

        form_class = QuizTitleForm if pk is not None else QuizCreateForm
        form = form_class(data, instance=quiz)
        questions = QuestionFormSet(data, instance=quiz)
        if data is not None:
            form_valid = form.is_valid()
            questions_valid = questions.is_valid()
            if form_valid and questions_valid:
                form.save()
                questions.save()
                messages.success(request, "Assessment saved.")
                return redirect("manage_assessments")
        return render(request, "lessons/assessment_form.html", {
            "form": form,
            "questions": questions,
            "title": "Edit assessment" if pk is not None else "Add assessment",
        })
