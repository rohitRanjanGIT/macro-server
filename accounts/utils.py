"""BMR / TDEE / calorie / macro calculation utilities.

All formulas match the React Native frontend (Mifflin-St Jeor).
"""

ACTIVITY_MULTIPLIERS = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "very": 1.725,
}

GOAL_OFFSETS = {
    "lose": -300,
    "gain": 300,
    "maintain": 0,
    "track": 0,
}

GOAL_MACROS = {
    "lose": {"carbs_pct": 40, "protein_pct": 30, "fat_pct": 30},
    "gain": {"carbs_pct": 40, "protein_pct": 35, "fat_pct": 25},
    "maintain": {"carbs_pct": 50, "protein_pct": 25, "fat_pct": 25},
    "track": {"carbs_pct": 50, "protein_pct": 25, "fat_pct": 25},
}


def calculate_bmr(sex: str, weight_kg: float, height_cm: float, age: int) -> float:
    """Mifflin-St Jeor formula."""
    male_bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
    female_bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age - 161
    if sex == "male":
        return male_bmr
    if sex == "female":
        return female_bmr
    return (male_bmr + female_bmr) / 2  # 'other'


def calculate_tdee(bmr: float, activity_level: str) -> float:
    return bmr * ACTIVITY_MULTIPLIERS.get(activity_level, 1.2)


def calculate_calorie_target(tdee: float, goal: str) -> int:
    return round(tdee + GOAL_OFFSETS.get(goal, 0))


def get_macro_split(goal: str) -> dict:
    return GOAL_MACROS.get(goal, GOAL_MACROS["track"])


def macro_grams(calories: int, percentage: int, cal_per_gram: float) -> float:
    return round(calories * (percentage / 100) / cal_per_gram, 1)
