from datetime import date

from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from core.mixins import UserFilterMixin
from .models import MealLog, MealLogEntry
from .serializers import (
    DailySummaryResponseSerializer,
    MealLogCreateSerializer,
    MealLogEntrySerializer,
    MealLogSerializer,
)
from .utils import aggregate_meals_by_type, apply_restaurant_adjustment


class MealLogViewSet(UserFilterMixin, viewsets.ModelViewSet):
    queryset = MealLog.objects.prefetch_related("entries")

    def get_serializer_class(self):
        if self.action == "create":
            return MealLogCreateSerializer
        return MealLogSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        query_date = self.request.query_params.get("date")
        meal_type = self.request.query_params.get("meal_type")
        if query_date:
            qs = qs.filter(date=query_date)
        else:
            qs = qs.filter(date=date.today())
        if meal_type:
            qs = qs.filter(meal_type=meal_type)
        return qs

    def perform_create(self, serializer):
        serializer.save()


class MealLogEntryView(APIView):
    """POST /meals/<meal_id>/entries/  — add entry to meal log.
    PATCH/DELETE /meals/entries/<entry_id>/  — update/delete entry.
    """

    def post(self, request, meal_id):
        try:
            meal_log = MealLog.objects.get(id=meal_id, user=request.user)
        except MealLog.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

        data = apply_restaurant_adjustment(request.data.copy())
        serializer = MealLogEntrySerializer(data=data)
        serializer.is_valid(raise_exception=True)
        serializer.save(meal_log=meal_log)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def patch(self, request, entry_id=None):
        try:
            entry = MealLogEntry.objects.get(
                id=entry_id, meal_log__user=request.user
            )
        except MealLogEntry.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

        serializer = MealLogEntrySerializer(entry, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, entry_id=None):
        try:
            entry = MealLogEntry.objects.get(
                id=entry_id, meal_log__user=request.user
            )
        except MealLogEntry.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

        entry.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class DailySummaryView(APIView):
    """GET /meals/daily-summary/?date=2026-04-10"""

    def get(self, request):
        query_date = request.query_params.get("date", str(date.today()))
        meals = aggregate_meals_by_type(request.user, query_date)

        calorie_target = 2000
        try:
            calorie_target = request.user.profile.daily_calorie_target or 2000
        except Exception:
            pass

        total_cal = sum(m["calories"] for m in meals.values())
        data = {
            "date": query_date,
            "total_calories": total_cal,
            "total_protein": sum(
                float(e.protein)
                for ml in MealLog.objects.filter(user=request.user, date=query_date)
                for e in ml.entries.all()
            ),
            "total_carbs": sum(
                float(e.carbs)
                for ml in MealLog.objects.filter(user=request.user, date=query_date)
                for e in ml.entries.all()
            ),
            "total_fat": sum(
                float(e.fat)
                for ml in MealLog.objects.filter(user=request.user, date=query_date)
                for e in ml.entries.all()
            ),
            "calorie_target": calorie_target,
            "remaining": calorie_target - total_cal,
            "meals": meals,
        }
        return Response(DailySummaryResponseSerializer(data).data)
