from django.contrib import admin
from .models import WaterLog


@admin.register(WaterLog)
class WaterLogAdmin(admin.ModelAdmin):
    list_display = ("user", "date", "glasses")
