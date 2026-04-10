import csv
import io
import json
from datetime import date, datetime

from django.http import HttpResponse
from rest_framework.response import Response
from rest_framework.views import APIView

from meals.models import MealLogEntry


class ExportDataView(APIView):
    """GET /export/?format=csv&from=2026-01-01&to=2026-04-10"""

    def get(self, request):
        fmt = request.query_params.get("format", "json")
        from_date = request.query_params.get("from")
        to_date = request.query_params.get("to")

        entries = MealLogEntry.objects.filter(
            meal_log__user=request.user
        ).select_related("meal_log")

        if from_date:
            entries = entries.filter(meal_log__date__gte=from_date)
        if to_date:
            entries = entries.filter(meal_log__date__lte=to_date)

        entries = entries.order_by("meal_log__date", "meal_log__meal_type")

        if fmt == "csv":
            return self._csv_response(entries)
        return self._json_response(entries)

    def _csv_response(self, entries):
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow([
            "date", "meal_type", "name", "servings",
            "calories", "protein", "carbs", "fat", "fiber", "sugar",
            "is_restaurant", "source",
        ])
        for e in entries:
            writer.writerow([
                e.meal_log.date, e.meal_log.meal_type, e.name, float(e.servings),
                float(e.calories), float(e.protein), float(e.carbs), float(e.fat),
                float(e.fiber), float(e.sugar), e.is_restaurant, e.source,
            ])
        response = HttpResponse(output.getvalue(), content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="macro_export.csv"'
        return response

    def _json_response(self, entries):
        data = []
        for e in entries:
            data.append({
                "date": str(e.meal_log.date),
                "meal_type": e.meal_log.meal_type,
                "name": e.name,
                "servings": float(e.servings),
                "calories": float(e.calories),
                "protein": float(e.protein),
                "carbs": float(e.carbs),
                "fat": float(e.fat),
                "fiber": float(e.fiber),
                "sugar": float(e.sugar),
                "is_restaurant": e.is_restaurant,
                "source": e.source,
            })
        response = HttpResponse(
            json.dumps({"entries": data}, indent=2),
            content_type="application/json",
        )
        response["Content-Disposition"] = 'attachment; filename="macro_export.json"'
        return response
