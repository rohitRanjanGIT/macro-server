import uuid

from django.conf import settings
from django.db import models


class Recipe(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="recipes"
    )
    name = models.CharField(max_length=200)
    serving = models.CharField(max_length=100, default="1 serving")
    servings = models.IntegerField(default=1)
    calories = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    protein = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    carbs = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    fat = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    color = models.CharField(max_length=7, default="#A78BFA")
    tags = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "recipes"
        ordering = ["-created_at"]

    def __str__(self):
        return self.name


class RecipeIngredient(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    recipe = models.ForeignKey(
        Recipe, on_delete=models.CASCADE, related_name="ingredients"
    )
    food_item = models.ForeignKey(
        "foods.FoodItem", on_delete=models.SET_NULL, null=True, blank=True
    )
    name = models.CharField(max_length=200)
    serving = models.CharField(max_length=100, default="1 serving")
    qty = models.DecimalField(max_digits=5, decimal_places=1, default=1)
    calories = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    protein = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    carbs = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    fat = models.DecimalField(max_digits=7, decimal_places=1, default=0)

    class Meta:
        db_table = "recipe_ingredients"

    def __str__(self):
        return f"{self.name} x{self.qty}"
