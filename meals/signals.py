from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from .models import MealLogEntry
from .utils import update_daily_summary


@receiver(post_save, sender=MealLogEntry)
def on_meal_entry_saved(sender, instance, **kwargs):
    meal_log = instance.meal_log
    update_daily_summary(meal_log.user, meal_log.date)


@receiver(post_delete, sender=MealLogEntry)
def on_meal_entry_deleted(sender, instance, **kwargs):
    meal_log = instance.meal_log
    update_daily_summary(meal_log.user, meal_log.date)
