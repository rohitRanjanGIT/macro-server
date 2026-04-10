from django.urls import path
from . import views

urlpatterns = [
    path("", views.ExportDataView.as_view(), name="export-data"),
]
