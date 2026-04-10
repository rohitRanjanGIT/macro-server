from django.urls import path
from . import views

urlpatterns = [
    path("", views.WaterLogView.as_view(), name="water-log"),
    path("increment/", views.WaterIncrementView.as_view(), name="water-increment"),
]
