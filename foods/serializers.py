from rest_framework import serializers
from .models import FoodItem


class FoodItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodItem
        fields = [
            "id", "name", "serving", "serving_grams",
            "calories", "protein", "carbs", "fat", "fiber", "sugar",
            "barcode", "source", "tags", "is_verified", "image_url",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class FoodItemListSerializer(serializers.ModelSerializer):
    """Compact version for search results."""

    class Meta:
        model = FoodItem
        fields = ["id", "name", "serving", "calories", "protein", "carbs", "fat", "tags"]


class FoodItemCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodItem
        fields = [
            "name", "serving", "serving_grams",
            "calories", "protein", "carbs", "fat", "fiber", "sugar",
            "barcode", "tags", "image_url",
        ]

    def create(self, validated_data):
        validated_data["source"] = "user"
        validated_data["created_by"] = self.context["request"].user
        return super().create(validated_data)
