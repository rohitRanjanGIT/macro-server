from django.urls import include, path
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"", views.RecipeViewSet, basename="recipe")

urlpatterns = [
    path("", include(router.urls)),
]
