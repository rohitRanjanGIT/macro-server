from django.contrib import admin
from .models import FoodItem


@admin.register(FoodItem)
class FoodItemAdmin(admin.ModelAdmin):
    list_display = ("name", "calories", "source", "is_verified", "barcode")
    list_filter = ("source", "is_verified")
    search_fields = ("name", "barcode")
