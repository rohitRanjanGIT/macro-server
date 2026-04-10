import uuid

from django.conf import settings
from django.db import models


class Combo(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="combos"
    )
    name = models.CharField(max_length=200)
    color = models.CharField(max_length=7, default="#4ADE80")
    calories = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    protein = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    carbs = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    fat = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    tags = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "combos"
        ordering = ["-created_at"]

    def __str__(self):
        return self.name


class ComboItem(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    combo = models.ForeignKey(Combo, on_delete=models.CASCADE, related_name="items")
    food_item = models.ForeignKey(
        "foods.FoodItem", on_delete=models.SET_NULL, null=True, blank=True
    )
    name = models.CharField(max_length=200)
    serving = models.CharField(max_length=100, default="1 serving")
    servings = models.DecimalField(max_digits=5, decimal_places=1, default=1)
    calories = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    protein = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    carbs = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    fat = models.DecimalField(max_digits=7, decimal_places=1, default=0)

    class Meta:
        db_table = "combo_items"

    def __str__(self):
        return f"{self.name} x{self.servings}"
