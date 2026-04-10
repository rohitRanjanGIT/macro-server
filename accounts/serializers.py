from rest_framework import serializers
from .models import User, UserProfile


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "full_name",
            "avatar_url",
            "is_onboarded",
            "voice_language",
            "unit_system",
            "meal_reminders",
            "notifications",
            "created_at",
        ]
        read_only_fields = ["id", "email", "is_onboarded", "created_at"]


class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "full_name",
            "avatar_url",
            "voice_language",
            "unit_system",
            "meal_reminders",
            "notifications",
        ]


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = [
            "id",
            "goal",
            "sex",
            "age",
            "height_cm",
            "weight_kg",
            "target_weight_kg",
            "activity_level",
            "daily_calorie_target",
            "carbs_pct",
            "protein_pct",
            "fat_pct",
            "bmr",
            "tdee",
        ]
        read_only_fields = [
            "id",
            "daily_calorie_target",
            "carbs_pct",
            "protein_pct",
            "fat_pct",
            "bmr",
            "tdee",
        ]
