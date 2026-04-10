from django.urls import path
from . import views

urlpatterns = [
    path("users/me/", views.UserMeView.as_view(), name="user-me"),
    path("users/me/profile/", views.UserProfileView.as_view(), name="user-profile"),
    path(
        "users/me/onboarding/complete/",
        views.CompleteOnboardingView.as_view(),
        name="complete-onboarding",
    ),
    path(
        "auth/account/delete/",
        views.DeleteAccountView.as_view(),
        name="delete-account",
    ),
]
