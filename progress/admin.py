from django.contrib import admin
from .models import DailySummary, Streak


@admin.register(DailySummary)
class DailySummaryAdmin(admin.ModelAdmin):
    list_display = ("user", "date", "total_calories", "calorie_target", "on_target")
    list_filter = ("on_target", "date")


@admin.register(Streak)
class StreakAdmin(admin.ModelAdmin):
    list_display = ("user", "current_streak", "longest_streak", "last_active_date")
