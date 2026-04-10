import uuid

from django.conf import settings
from django.db import models


class FoodItem(models.Model):
    SOURCE_CHOICES = [
        ("system", "System"),
        ("user", "User"),
        ("scan", "Scan"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200, db_index=True)
    serving = models.CharField(max_length=100)  # e.g. "1 katori (150g)"
    serving_grams = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    calories = models.DecimalField(max_digits=7, decimal_places=1)
    protein = models.DecimalField(max_digits=7, decimal_places=1)
    carbs = models.DecimalField(max_digits=7, decimal_places=1)
    fat = models.DecimalField(max_digits=7, decimal_places=1)
    fiber = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    sugar = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    barcode = models.CharField(max_length=50, unique=True, null=True, blank=True)
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default="system")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="food_items",
    )
    tags = models.JSONField(default=list, blank=True)
    is_verified = models.BooleanField(default=False)
    image_url = models.URLField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "food_items"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.calories} cal)"
