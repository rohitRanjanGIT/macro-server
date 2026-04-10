from django.contrib import admin
from .models import MealPlan


@admin.register(MealPlan)
class MealPlanAdmin(admin.ModelAdmin):
    list_display = ("user", "date", "meal_type", "name", "calories")
    list_filter = ("meal_type", "date")
