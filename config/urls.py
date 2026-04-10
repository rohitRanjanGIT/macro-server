from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    # API v1
    path("api/v1/", include("accounts.urls")),
    path("api/v1/foods/", include("foods.urls")),
    path("api/v1/recipes/", include("recipes.urls")),
    path("api/v1/combos/", include("combos.urls")),
    path("api/v1/meals/", include("meals.urls")),
    path("api/v1/water/", include("water.urls")),
    path("api/v1/meal-plans/", include("meal_plans.urls")),
    path("api/v1/progress/", include("progress.urls")),
    path("api/v1/scan/", include("scanning.urls")),
    path("api/v1/export/", include("export.urls")),
]
