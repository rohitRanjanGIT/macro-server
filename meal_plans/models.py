import uuid

from django.conf import settings
from django.db import models

from meals.models import MEAL_TYPE_CHOICES


class MealPlan(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="meal_plans"
    )
    date = models.DateField(db_index=True)
    meal_type = models.CharField(max_length=20, choices=MEAL_TYPE_CHOICES)
    recipe = models.ForeignKey(
        "recipes.Recipe", on_delete=models.SET_NULL, null=True, blank=True
    )
    combo = models.ForeignKey(
        "combos.Combo", on_delete=models.SET_NULL, null=True, blank=True
    )
    food_item = models.ForeignKey(
        "foods.FoodItem", on_delete=models.SET_NULL, null=True, blank=True
    )
    name = models.CharField(max_length=200)
    calories = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    protein = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    carbs = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    fat = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "meal_plans"
        indexes = [models.Index(fields=["user", "date"])]
        ordering = ["date", "meal_type"]

    def __str__(self):
        return f"{self.date} - {self.meal_type} - {self.name}"
