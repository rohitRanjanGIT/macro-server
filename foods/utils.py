import requests as http_requests
from django.db.models import Q

from .models import FoodItem


def search_foods(query: str, tags: list = None, source: str = None, user=None):
    """Search food items by name with optional filters.

    Returns system items + the requesting user's own items.
    """
    qs = FoodItem.objects.filter(
        Q(source="system") | Q(created_by=user)
    )
    if query:
        qs = qs.filter(name__icontains=query)
    if tags:
        for tag in tags:
            qs = qs.filter(tags__contains=[tag])
    if source:
        qs = qs.filter(source=source)
    return qs


def get_recent_foods(user, limit: int = 20):
    """Return the user's most recently logged distinct food items."""
    from meals.models import MealLogEntry

    recent_ids = (
        MealLogEntry.objects.filter(meal_log__user=user, food_item__isnull=False)
        .order_by("-created_at")
        .values_list("food_item_id", flat=True)
        .distinct()[:limit]
    )
    return FoodItem.objects.filter(id__in=list(recent_ids))


def lookup_barcode_external(barcode: str) -> dict | None:
    """Lookup a barcode via Open Food Facts API."""
    url = f"https://world.openfoodfacts.org/api/v2/product/{barcode}"
    try:
        resp = http_requests.get(url, timeout=5)
        if resp.status_code != 200:
            return None
        data = resp.json()
        if data.get("status") != 1:
            return None
        product = data["product"]
        nutrients = product.get("nutriments", {})
        return {
            "name": product.get("product_name", "Unknown"),
            "serving": product.get("serving_size", "1 serving"),
            "serving_grams": nutrients.get("serving_quantity", 100),
            "calories": nutrients.get("energy-kcal_100g", 0),
            "protein": nutrients.get("proteins_100g", 0),
            "carbs": nutrients.get("carbohydrates_100g", 0),
            "fat": nutrients.get("fat_100g", 0),
            "fiber": nutrients.get("fiber_100g", 0),
            "sugar": nutrients.get("sugars_100g", 0),
            "barcode": barcode,
        }
    except http_requests.RequestException:
        return None


def create_food_from_barcode(barcode_data: dict, user) -> FoodItem:
    """Create a FoodItem from external barcode lookup data."""
    return FoodItem.objects.create(
        source="scan",
        created_by=user,
        **barcode_data,
    )
