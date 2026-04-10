from rest_framework import serializers
from .models import Recipe, RecipeIngredient


class RecipeIngredientSerializer(serializers.ModelSerializer):
    class Meta:
        model = RecipeIngredient
        fields = [
            "id", "food_item", "name", "serving", "qty",
            "calories", "protein", "carbs", "fat",
        ]
        read_only_fields = ["id"]


class RecipeSerializer(serializers.ModelSerializer):
    ingredients = RecipeIngredientSerializer(many=True, read_only=True)

    class Meta:
        model = Recipe
        fields = [
            "id", "name", "serving", "servings",
            "calories", "protein", "carbs", "fat",
            "color", "tags", "ingredients", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "calories", "protein", "carbs", "fat", "created_at", "updated_at"]


class RecipeListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Recipe
        fields = [
            "id", "name", "serving", "servings",
            "calories", "protein", "carbs", "fat",
            "color", "tags", "created_at",
        ]


class RecipeCreateSerializer(serializers.ModelSerializer):
    ingredients = RecipeIngredientSerializer(many=True)

    class Meta:
        model = Recipe
        fields = [
            "name", "serving", "servings", "color", "tags", "ingredients",
        ]

    def _compute_totals(self, ingredients_data):
        totals = {"calories": 0, "protein": 0, "carbs": 0, "fat": 0}
        for ing in ingredients_data:
            qty = float(ing.get("qty", 1))
            totals["calories"] += float(ing.get("calories", 0)) * qty
            totals["protein"] += float(ing.get("protein", 0)) * qty
            totals["carbs"] += float(ing.get("carbs", 0)) * qty
            totals["fat"] += float(ing.get("fat", 0)) * qty
        return totals

    def create(self, validated_data):
        ingredients_data = validated_data.pop("ingredients")
        totals = self._compute_totals(ingredients_data)
        recipe = Recipe.objects.create(
            user=self.context["request"].user,
            **validated_data,
            **totals,
        )
        for ing_data in ingredients_data:
            RecipeIngredient.objects.create(recipe=recipe, **ing_data)
        return recipe

    def update(self, instance, validated_data):
        ingredients_data = validated_data.pop("ingredients", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if ingredients_data is not None:
            instance.ingredients.all().delete()
            for ing_data in ingredients_data:
                RecipeIngredient.objects.create(recipe=instance, **ing_data)
            totals = self._compute_totals(ingredients_data)
            for attr, value in totals.items():
                setattr(instance, attr, value)

        instance.save()
        return instance
