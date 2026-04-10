import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models

from .utils import (
    calculate_bmr,
    calculate_calorie_target,
    calculate_tdee,
    get_macro_split,
)


class User(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    clerk_id = models.CharField(max_length=200, unique=True, db_index=True)
    email = models.EmailField(unique=True, blank=True, default="")
    full_name = models.CharField(max_length=100, blank=True, default="")
    avatar_url = models.URLField(blank=True, default="")
    is_onboarded = models.BooleanField(default=False)
    voice_language = models.CharField(max_length=20, default="hinglish")
    unit_system = models.CharField(
        max_length=10,
        choices=[("metric", "Metric"), ("imperial", "Imperial")],
        default="metric",
    )
    meal_reminders = models.BooleanField(default=True)
    notifications = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # username is kept for AbstractUser compatibility but not used for login
    USERNAME_FIELD = "clerk_id"
    REQUIRED_FIELDS = ["username"]

    class Meta:
        db_table = "users"

    def __str__(self):
        return self.full_name or self.email or self.clerk_id


class UserProfile(models.Model):
    GOAL_CHOICES = [
        ("lose", "Lose"),
        ("gain", "Gain"),
        ("maintain", "Maintain"),
        ("track", "Track"),
    ]
    SEX_CHOICES = [
        ("male", "Male"),
        ("female", "Female"),
        ("other", "Other"),
    ]
    ACTIVITY_CHOICES = [
        ("sedentary", "Sedentary"),
        ("light", "Light"),
        ("moderate", "Moderate"),
        ("very", "Very"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    goal = models.CharField(max_length=10, choices=GOAL_CHOICES)
    sex = models.CharField(max_length=10, choices=SEX_CHOICES)
    age = models.PositiveIntegerField()
    height_cm = models.DecimalField(max_digits=5, decimal_places=1)
    weight_kg = models.DecimalField(max_digits=5, decimal_places=1)
    target_weight_kg = models.DecimalField(
        max_digits=5, decimal_places=1, null=True, blank=True
    )
    activity_level = models.CharField(max_length=15, choices=ACTIVITY_CHOICES)

    # Computed fields
    daily_calorie_target = models.IntegerField(default=0)
    carbs_pct = models.IntegerField(default=50)
    protein_pct = models.IntegerField(default=25)
    fat_pct = models.IntegerField(default=25)
    bmr = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    tdee = models.DecimalField(max_digits=7, decimal_places=2, default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "user_profiles"

    def save(self, **kwargs):
        self.bmr = calculate_bmr(
            self.sex, float(self.weight_kg), float(self.height_cm), self.age
        )
        self.tdee = calculate_tdee(float(self.bmr), self.activity_level)
        self.daily_calorie_target = calculate_calorie_target(
            float(self.tdee), self.goal
        )
        macros = get_macro_split(self.goal)
        self.carbs_pct = macros["carbs_pct"]
        self.protein_pct = macros["protein_pct"]
        self.fat_pct = macros["fat_pct"]
        super().save(**kwargs)

    def __str__(self):
        return f"{self.user} - {self.goal}"
