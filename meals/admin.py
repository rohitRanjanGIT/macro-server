from django.contrib import admin
from .models import MealLog, MealLogEntry


class MealLogEntryInline(admin.TabularInline):
    model = MealLogEntry
    extra = 0


@admin.register(MealLog)
class MealLogAdmin(admin.ModelAdmin):
    list_display = ("user", "date", "meal_type", "created_at")
    list_filter = ("meal_type", "date")
    inlines = [MealLogEntryInline]
