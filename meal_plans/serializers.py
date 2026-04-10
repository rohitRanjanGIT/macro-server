from rest_framework import serializers
from .models import MealPlan


class MealPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = MealPlan
        fields = [
            "id", "date", "meal_type",
            "recipe", "combo", "food_item",
            "name", "calories", "protein", "carbs", "fat",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
