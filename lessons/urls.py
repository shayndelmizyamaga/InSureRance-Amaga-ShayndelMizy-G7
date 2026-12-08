
from django.urls import path

from . import assessment_views, resources

from .views import (
    LessonListView,
    LessonDetailView,
    AdminLessonListView,
    LessonCreateView,
    LessonUpdateView,
    LessonDeleteView,
    mark_lesson_completed,
)

urlpatterns = [
    path("insurance-corner/", resources.insurance_corner, name="insurance_corner"),
    path("manage/resources/", resources.ManageResourcesView.as_view(), name="manage_resources"),
    path("manage/resources/add/", resources.ResourceCreateView.as_view(), name="resource_create"),
    path("manage/resources/<int:pk>/edit/", resources.ResourceUpdateView.as_view(), name="resource_update"),
    path("assessments/", assessment_views.assessment_list, name="assessment_list"),
    path("assessments/<int:pk>/<str:stage>/", assessment_views.take_quiz, name="take_quiz"),
    path("results/<int:pk>/", assessment_views.quiz_result, name="quiz_result"),
    path("manage/assessments/", assessment_views.ManageAssessmentsView.as_view(), name="manage_assessments"),
    path("manage/assessments/add/", assessment_views.EditAssessmentView.as_view(), name="assessment_create"),
    path("manage/assessments/<int:pk>/", assessment_views.EditAssessmentView.as_view(), name="assessment_update"),
    # STUDENT LESSON PAGES
    path(
        "",
        LessonListView.as_view(),
        name="lesson_list"
    ),
    path(
        "<int:pk>/",
        LessonDetailView.as_view(),
        name="lesson_detail"
    ),

    # STUDENT LESSON PROGRESS
    path(
        "<int:pk>/complete/",
        mark_lesson_completed,
        name="mark_lesson_completed"
    ),

    # ADMIN LESSON MANAGEMENT
    path(
        "manage/",
        AdminLessonListView.as_view(),
        name="admin_lesson_list"
    ),
    path(
        "manage/add/",
        LessonCreateView.as_view(),
        name="lesson_create"
    ),
    path(
        "manage/<int:pk>/edit/",
        LessonUpdateView.as_view(),
        name="lesson_update"
    ),
    path(
        "manage/<int:pk>/delete/",
        LessonDeleteView.as_view(),
        name="lesson_delete"
    ),
]
