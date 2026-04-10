from rest_framework import serializers
from .models import MealLog, MealLogEntry


class MealLogEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = MealLogEntry
        fields = [
            "id", "food_item", "recipe", "combo",
            "name", "description", "servings",
            "calories", "protein", "carbs", "fat", "fiber", "sugar",
            "is_restaurant", "source", "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class MealLogSerializer(serializers.ModelSerializer):
    entries = MealLogEntrySerializer(many=True, read_only=True)

    class Meta:
        model = MealLog
        fields = ["id", "date", "meal_type", "entries", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]


class MealLogCreateSerializer(serializers.ModelSerializer):
    entries = MealLogEntrySerializer(many=True)

    class Meta:
        model = MealLog
        fields = ["date", "meal_type", "entries"]

    def create(self, validated_data):
        from .utils import apply_restaurant_adjustment, get_or_create_meal_log

        entries_data = validated_data.pop("entries")
        user = self.context["request"].user
        meal_log = get_or_create_meal_log(
            user, validated_data["date"], validated_data["meal_type"]
        )
        for entry_data in entries_data:
            entry_data = apply_restaurant_adjustment(entry_data)
            MealLogEntry.objects.create(meal_log=meal_log, **entry_data)
        return meal_log


class DailySummaryResponseSerializer(serializers.Serializer):
    date = serializers.DateField()
    total_calories = serializers.FloatField()
    total_protein = serializers.FloatField()
    total_carbs = serializers.FloatField()
    total_fat = serializers.FloatField()
    calorie_target = serializers.IntegerField()
    remaining = serializers.FloatField()
    meals = serializers.DictField()
