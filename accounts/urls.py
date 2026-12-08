from .views import check_username
from django.urls import path

from .insurance_profile import insurance_profile
from .views import SignUpView, ProfileUpdateView

urlpatterns = [
    path("insurance-profile/", insurance_profile, name="insurance_profile"),
    path(
        "signup/",
        SignUpView.as_view(),
        name="signup"
    ),
    path(
        "profile/",
        ProfileUpdateView.as_view(),
        name="profile_edit"
    ),
    path(
        "check-username/", 
        check_username, 
        name="check_username"),
]
