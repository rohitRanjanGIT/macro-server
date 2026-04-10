from rest_framework import serializers
from .models import Combo, ComboItem


class ComboItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ComboItem
        fields = [
            "id", "food_item", "name", "serving", "servings",
            "calories", "protein", "carbs", "fat",
        ]
        read_only_fields = ["id"]


class ComboSerializer(serializers.ModelSerializer):
    items = ComboItemSerializer(many=True, read_only=True)

    class Meta:
        model = Combo
        fields = [
            "id", "name", "color",
            "calories", "protein", "carbs", "fat",
            "tags", "items", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "calories", "protein", "carbs", "fat", "created_at", "updated_at"]


class ComboListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Combo
        fields = [
            "id", "name", "color",
            "calories", "protein", "carbs", "fat",
            "tags", "created_at",
        ]


class ComboCreateSerializer(serializers.ModelSerializer):
    items = ComboItemSerializer(many=True)

    class Meta:
        model = Combo
        fields = ["name", "color", "tags", "items"]

    def _compute_totals(self, items_data):
        totals = {"calories": 0, "protein": 0, "carbs": 0, "fat": 0}
        for item in items_data:
            servings = float(item.get("servings", 1))
            totals["calories"] += float(item.get("calories", 0)) * servings
            totals["protein"] += float(item.get("protein", 0)) * servings
            totals["carbs"] += float(item.get("carbs", 0)) * servings
            totals["fat"] += float(item.get("fat", 0)) * servings
        return totals

    def create(self, validated_data):
        items_data = validated_data.pop("items")
        totals = self._compute_totals(items_data)
        combo = Combo.objects.create(
            user=self.context["request"].user,
            **validated_data,
            **totals,
        )
        for item_data in items_data:
            ComboItem.objects.create(combo=combo, **item_data)
        return combo

    def update(self, instance, validated_data):
        items_data = validated_data.pop("items", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if items_data is not None:
            instance.items.all().delete()
            for item_data in items_data:
                ComboItem.objects.create(combo=instance, **item_data)
            totals = self._compute_totals(items_data)
            for attr, value in totals.items():
                setattr(instance, attr, value)

        instance.save()
        return instance
