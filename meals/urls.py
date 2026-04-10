from django.urls import include, path
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"", views.MealLogViewSet, basename="meallog")

urlpatterns = [
    path(
        "daily-summary/",
        views.DailySummaryView.as_view(),
        name="daily-summary",
    ),
    path(
        "<uuid:meal_id>/entries/",
        views.MealLogEntryView.as_view(),
        name="meal-add-entry",
    ),
    path(
        "entries/<uuid:entry_id>/",
        views.MealLogEntryView.as_view(),
        name="meal-entry-detail",
    ),
    path("", include(router.urls)),
]
