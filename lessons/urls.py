
from django.urls import path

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
