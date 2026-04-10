from django.contrib import admin
from .models import FoodScanLog


@admin.register(FoodScanLog)
class FoodScanLogAdmin(admin.ModelAdmin):
    list_display = ("user", "scan_type", "detected_food", "confidence", "was_accepted", "created_at")
    list_filter = ("scan_type", "was_accepted")
