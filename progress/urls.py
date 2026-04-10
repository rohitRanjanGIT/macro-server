from django.urls import path
from . import views

urlpatterns = [
    path("streak/", views.StreakView.as_view(), name="streak"),
    path("trends/", views.TrendsView.as_view(), name="trends"),
    path("summary/", views.SummaryView.as_view(), name="summary"),
    path("insights/", views.InsightsView.as_view(), name="insights"),
]
