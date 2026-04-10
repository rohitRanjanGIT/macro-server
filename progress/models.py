import uuid

from django.conf import settings
from django.db import models


class DailySummary(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="daily_summaries"
    )
    date = models.DateField(db_index=True)
    total_calories = models.IntegerField(default=0)
    total_protein = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    total_carbs = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    total_fat = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    calorie_target = models.IntegerField(default=2000)
    on_target = models.BooleanField(default=False)
    water_glasses = models.IntegerField(default=0)
    meals_logged = models.IntegerField(default=0)

    class Meta:
        db_table = "daily_summaries"
        unique_together = ("user", "date")
        ordering = ["-date"]

    def __str__(self):
        return f"{self.user} - {self.date} - {self.total_calories} cal"


class Streak(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="streak"
    )
    current_streak = models.IntegerField(default=0)
    longest_streak = models.IntegerField(default=0)
    last_active_date = models.DateField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "streaks"

    def __str__(self):
        return f"{self.user} - {self.current_streak} day streak"
