from datetime import date as date_type

from django.db.models import Count, Sum

from .models import MealLog, MealLogEntry, MEAL_TYPE_CHOICES


def get_or_create_meal_log(user, log_date, meal_type):
    meal_log, _ = MealLog.objects.get_or_create(
        user=user, date=log_date, meal_type=meal_type
    )
    return meal_log


def apply_restaurant_adjustment(entry_data: dict) -> dict:
    """If is_restaurant=True, increase calories by 25% and fat proportionally."""
    if entry_data.get("is_restaurant"):
        entry_data["calories"] = round(float(entry_data["calories"]) * 1.25, 1)
        entry_data["fat"] = round(float(entry_data["fat"]) * 1.25, 1)
    return entry_data


def update_daily_summary(user, summary_date: date_type):
    """Recalculate DailySummary for user + date."""
    from progress.models import DailySummary
    from water.models import WaterLog

    entries = MealLogEntry.objects.filter(
        meal_log__user=user, meal_log__date=summary_date
    )
    agg = entries.aggregate(
        total_calories=Sum("calories"),
        total_protein=Sum("protein"),
        total_carbs=Sum("carbs"),
        total_fat=Sum("fat"),
        meals_logged=Count("id"),
    )
    water = WaterLog.objects.filter(user=user, date=summary_date).first()

    calorie_target = 2000
    try:
        calorie_target = user.profile.daily_calorie_target or 2000
    except Exception:
        pass

    total_cal = agg["total_calories"] or 0
    on_target = abs(float(total_cal) - calorie_target) <= calorie_target * 0.1

    DailySummary.objects.update_or_create(
        user=user,
        date=summary_date,
        defaults={
            "total_calories": total_cal,
            "total_protein": agg["total_protein"] or 0,
            "total_carbs": agg["total_carbs"] or 0,
            "total_fat": agg["total_fat"] or 0,
            "calorie_target": calorie_target,
            "on_target": on_target,
            "water_glasses": water.glasses if water else 0,
            "meals_logged": agg["meals_logged"] or 0,
        },
    )

    # Update streak
    from progress.utils import update_streak
    update_streak(user)


def aggregate_meals_by_type(user, summary_date: date_type) -> dict:
    """Group MealLogEntries by meal_type for a date."""
    result = {}
    for meal_type, _ in MEAL_TYPE_CHOICES:
        agg = MealLogEntry.objects.filter(
            meal_log__user=user,
            meal_log__date=summary_date,
            meal_log__meal_type=meal_type,
        ).aggregate(calories=Sum("calories"), count=Count("id"))
        result[meal_type] = {
            "calories": float(agg["calories"] or 0),
            "count": agg["count"],
        }
    return result
