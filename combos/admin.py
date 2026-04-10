from django.contrib import admin
from .models import Combo, ComboItem


class ComboItemInline(admin.TabularInline):
    model = ComboItem
    extra = 0


@admin.register(Combo)
class ComboAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "calories", "created_at")
    inlines = [ComboItemInline]
