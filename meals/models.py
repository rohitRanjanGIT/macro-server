import uuid
from datetime import date

from django.conf import settings
from django.db import models


MEAL_TYPE_CHOICES = [
    ("breakfast", "Breakfast"),
    ("lunch", "Lunch"),
    ("dinner", "Dinner"),
    ("morning_snack", "Morning Snack"),
    ("afternoon_snack", "Afternoon Snack"),
    ("evening_snack", "Evening Snack"),
]

SOURCE_CHOICES = [
    ("manual", "Manual"),
    ("voice", "Voice"),
    ("camera", "Camera"),
    ("barcode", "Barcode"),
]


class MealLog(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="meal_logs"
    )
    date = models.DateField(default=date.today, db_index=True)
    meal_type = models.CharField(max_length=20, choices=MEAL_TYPE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "meal_logs"
        indexes = [
            models.Index(fields=["user", "date"]),
            models.Index(fields=["user", "date", "meal_type"]),
        ]
        ordering = ["-date", "meal_type"]

    def __str__(self):
        return f"{self.user} - {self.date} - {self.meal_type}"


class MealLogEntry(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    meal_log = models.ForeignKey(
        MealLog, on_delete=models.CASCADE, related_name="entries"
    )
    food_item = models.ForeignKey(
        "foods.FoodItem", on_delete=models.SET_NULL, null=True, blank=True
    )
    recipe = models.ForeignKey(
        "recipes.Recipe", on_delete=models.SET_NULL, null=True, blank=True
    )
    combo = models.ForeignKey(
        "combos.Combo", on_delete=models.SET_NULL, null=True, blank=True
    )
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True, default="")
    servings = models.DecimalField(max_digits=5, decimal_places=1, default=1)
    calories = models.DecimalField(max_digits=7, decimal_places=1)
    protein = models.DecimalField(max_digits=7, decimal_places=1)
    carbs = models.DecimalField(max_digits=7, decimal_places=1)
    fat = models.DecimalField(max_digits=7, decimal_places=1)
    fiber = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    sugar = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    is_restaurant = models.BooleanField(default=False)
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default="manual")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "meal_log_entries"
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.name} ({self.calories} cal)"
