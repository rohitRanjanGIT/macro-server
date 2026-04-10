from datetime import date, timedelta

from .models import DailySummary, Streak


def update_streak(user):
    """Update streak based on meal logging activity."""
    streak, _ = Streak.objects.get_or_create(user=user)
    today = date.today()

    if streak.last_active_date == today:
        return  # Already counted today

    if streak.last_active_date == today - timedelta(days=1):
        streak.current_streak += 1
    elif streak.last_active_date is None or streak.last_active_date < today - timedelta(days=1):
        streak.current_streak = 1

    streak.last_active_date = today
    streak.longest_streak = max(streak.longest_streak, streak.current_streak)
    streak.save()


def get_week_status(user, reference_date: date) -> list[dict]:
    """Return 7-day logging status for streak display."""
    start = reference_date - timedelta(days=6)
    summaries = {
        s.date: s.meals_logged > 0
        for s in DailySummary.objects.filter(
            user=user, date__range=(start, reference_date)
        )
    }
    return [
        {"date": str(start + timedelta(days=i)),
         "logged": summaries.get(start + timedelta(days=i), False)}
        for i in range(7)
    ]


def get_trend_data(user, period: str, reference_date: date) -> list[dict]:
    """Fetch daily summary data for weekly (7d) or monthly (30d) period."""
    days = 7 if period == "weekly" else 30
    start = reference_date - timedelta(days=days - 1)
    summaries = {
        s.date: s
        for s in DailySummary.objects.filter(
            user=user, date__range=(start, reference_date)
        )
    }
    result = []
    for i in range(days):
        d = start + timedelta(days=i)
        s = summaries.get(d)
        result.append({
            "date": str(d),
            "calories": s.total_calories if s else 0,
            "protein": float(s.total_protein) if s else 0,
            "carbs": float(s.total_carbs) if s else 0,
            "fat": float(s.total_fat) if s else 0,
            "target": s.calorie_target if s else 2000,
        })
    return result


def compute_summary_stats(user, period: str, reference_date: date) -> dict:
    """Compute average calories, days on target, best/worst day."""
    days = 7 if period == "weekly" else 30
    start = reference_date - timedelta(days=days - 1)
    summaries = list(
        DailySummary.objects.filter(
            user=user, date__range=(start, reference_date)
        )
    )
    if not summaries:
        return {
            "avg_calories": 0,
            "days_on_target": 0,
            "best_day": None,
            "worst_day": None,
            "total_days": days,
        }

    total_cal = sum(s.total_calories for s in summaries)
    avg = round(total_cal / len(summaries))
    on_target = sum(1 for s in summaries if s.on_target)

    best = min(summaries, key=lambda s: abs(s.total_calories - s.calorie_target))
    worst = max(summaries, key=lambda s: abs(s.total_calories - s.calorie_target))

    return {
        "avg_calories": avg,
        "days_on_target": on_target,
        "best_day": {"date": str(best.date), "calories": best.total_calories},
        "worst_day": {"date": str(worst.date), "calories": worst.total_calories},
        "total_days": days,
    }


def generate_insights(user, period: str = "weekly") -> list[dict]:
    """Generate insight cards from recent DailySummary data."""
    days = 7 if period == "weekly" else 30
    reference_date = date.today()
    start = reference_date - timedelta(days=days - 1)
    summaries = list(
        DailySummary.objects.filter(
            user=user, date__range=(start, reference_date)
        )
    )
    insights = []

    if not summaries:
        insights.append({
            "type": "tip",
            "title": "Start logging",
            "message": "Log your first meal to see insights here.",
        })
        return insights

    # Streak milestones
    try:
        streak = user.streak
        for milestone in [7, 14, 30, 60, 90]:
            if streak.current_streak == milestone:
                insights.append({
                    "type": "success",
                    "title": f"{milestone}-day streak!",
                    "message": f"You've logged meals for {milestone} days in a row. Keep it up!",
                })
    except Streak.DoesNotExist:
        pass

    # Consistently on target
    on_target_days = sum(1 for s in summaries if s.on_target)
    if on_target_days >= 5:
        insights.append({
            "type": "success",
            "title": "On target",
            "message": f"You hit your calorie target {on_target_days} out of the last {len(summaries)} days.",
        })

    # Over/under target warnings
    over_days = sum(
        1 for s in summaries
        if s.total_calories > s.calorie_target * 1.15
    )
    under_days = sum(
        1 for s in summaries
        if s.total_calories < s.calorie_target * 0.85 and s.meals_logged > 0
    )
    if over_days >= 3:
        insights.append({
            "type": "warning",
            "title": "Consistently over target",
            "message": f"You exceeded your calorie target by 15%+ on {over_days} days this period.",
        })
    if under_days >= 3:
        insights.append({
            "type": "warning",
            "title": "Consistently under target",
            "message": f"You were 15%+ under your calorie target on {under_days} days.",
        })

    # Low water intake
    low_water = sum(1 for s in summaries if s.water_glasses < 4)
    if low_water >= 3:
        insights.append({
            "type": "tip",
            "title": "Drink more water",
            "message": f"You had fewer than 4 glasses of water on {low_water} days. Try setting reminders.",
        })

    # Skipped meals
    low_meals = sum(1 for s in summaries if 0 < s.meals_logged < 2)
    if low_meals >= 3:
        insights.append({
            "type": "tip",
            "title": "Log all your meals",
            "message": f"You logged fewer than 2 meals on {low_meals} days. Tracking all meals gives better insights.",
        })

    return insights
