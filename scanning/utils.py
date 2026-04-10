"""AI scanning utilities — Gemini Vision for food detection, voice parsing.

Requires GEMINI_API_KEY in settings.
"""

import json

import requests as http_requests
from django.conf import settings

from foods.models import FoodItem
from foods.utils import lookup_barcode_external, create_food_from_barcode
from .models import FoodScanLog

PORTION_UNITS = {
    "katori": 150,
    "roti": 40,
    "glass": 250,
    "spoon": 15,
    "bowl": 200,
    "plate": 300,
    "piece": None,
}


def analyze_food_image(image_file) -> dict:
    """Send image to Gemini Vision API for food detection."""
    import base64

    api_key = settings.GEMINI_API_KEY
    if not api_key:
        return {
            "detected_food": "Unknown",
            "confidence": 0,
            "ingredients": [],
            "nutrition": {"calories": 0, "protein": 0, "carbs": 0, "fat": 0},
            "portion": {"amount": 1, "unit": "serving", "grams": 100},
        }

    image_data = base64.b64encode(image_file.read()).decode("utf-8")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={api_key}"

    prompt = (
        "Identify this Indian food item. Return a JSON object with: "
        '"detected_food" (string), "confidence" (0-1 float), '
        '"ingredients" (list of strings), '
        '"nutrition" (object with calories, protein, carbs, fat as numbers per serving), '
        '"portion" (object with amount as number, unit as string like katori/roti/bowl, grams as number). '
        "Return ONLY valid JSON, no markdown."
    )

    payload = {
        "contents": [{
            "parts": [
                {"text": prompt},
                {"inline_data": {"mime_type": "image/jpeg", "data": image_data}},
            ]
        }]
    }

    try:
        resp = http_requests.post(url, json=payload, timeout=15)
        resp.raise_for_status()
        result = resp.json()
        text = result["candidates"][0]["content"]["parts"][0]["text"]
        # Strip markdown code fences if present
        text = text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1]
            text = text.rsplit("```", 1)[0]
        return json.loads(text)
    except Exception:
        return {
            "detected_food": "Unknown",
            "confidence": 0,
            "ingredients": [],
            "nutrition": {"calories": 0, "protein": 0, "carbs": 0, "fat": 0},
            "portion": {"amount": 1, "unit": "serving", "grams": 100},
        }


def parse_voice_input(transcription: str) -> list[dict]:
    """Parse a voice transcription into individual food items via Gemini."""
    api_key = settings.GEMINI_API_KEY
    if not api_key:
        return []

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={api_key}"

    prompt = (
        f"Parse this Indian meal description into individual food items: '{transcription}'. "
        "Return a JSON array where each item has: "
        '"name" (string), "servings" (number), "calories" (number), '
        '"protein" (number), "carbs" (number), "fat" (number). '
        "Estimate realistic Indian food nutrition values per serving. "
        "Return ONLY valid JSON array, no markdown."
    )

    try:
        resp = http_requests.post(
            url,
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=10,
        )
        resp.raise_for_status()
        result = resp.json()
        text = result["candidates"][0]["content"]["parts"][0]["text"]
        text = text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1]
            text = text.rsplit("```", 1)[0]
        return json.loads(text)
    except Exception:
        return []


def lookup_barcode(barcode: str, user=None) -> dict | None:
    """Check local DB, then external API for barcode."""
    try:
        food = FoodItem.objects.get(barcode=barcode)
        return {
            "found": True,
            "food_item": {
                "id": str(food.id),
                "name": food.name,
                "serving": food.serving,
                "calories": float(food.calories),
                "protein": float(food.protein),
                "carbs": float(food.carbs),
                "fat": float(food.fat),
                "barcode": food.barcode,
            },
        }
    except FoodItem.DoesNotExist:
        pass

    external = lookup_barcode_external(barcode)
    if external and user:
        food = create_food_from_barcode(external, user)
        return {
            "found": True,
            "food_item": {
                "id": str(food.id),
                "name": food.name,
                "serving": food.serving,
                "calories": float(food.calories),
                "protein": float(food.protein),
                "carbs": float(food.carbs),
                "fat": float(food.fat),
                "barcode": food.barcode,
            },
        }

    return {"found": False, "food_item": None}


def log_scan_attempt(user, scan_type, raw_response, detected_food="", confidence=None, was_accepted=False, image_url="", barcode_value=""):
    return FoodScanLog.objects.create(
        user=user,
        scan_type=scan_type,
        image_url=image_url,
        barcode_value=barcode_value,
        raw_response=raw_response,
        detected_food=detected_food,
        confidence=confidence,
        was_accepted=was_accepted,
    )


def convert_portion(amount: float, unit: str, grams_per_unit: float = None) -> float:
    """Convert portion amount + unit into grams."""
    if grams_per_unit is not None:
        return amount * grams_per_unit
    gpu = PORTION_UNITS.get(unit)
    if gpu is None:
        return amount * 100  # fallback
    return amount * gpu
