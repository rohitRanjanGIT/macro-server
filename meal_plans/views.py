from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from core.mixins import AutoUserMixin, UserFilterMixin
from meals.models import MealLogEntry
from meals.utils import get_or_create_meal_log
from .models import MealPlan
from .serializers import MealPlanSerializer


class MealPlanViewSet(UserFilterMixin, AutoUserMixin, viewsets.ModelViewSet):
    queryset = MealPlan.objects.all()
    serializer_class = MealPlanSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        start = self.request.query_params.get("start_date")
        end = self.request.query_params.get("end_date")
        if start:
            qs = qs.filter(date__gte=start)
        if end:
            qs = qs.filter(date__lte=end)
        return qs

    @action(detail=True, methods=["post"])
    def log(self, request, pk=None):
        """POST /meal-plans/<id>/log/ — convert plan into an actual meal log entry."""
        plan = self.get_object()
        meal_log = get_or_create_meal_log(request.user, plan.date, plan.meal_type)
        MealLogEntry.objects.create(
            meal_log=meal_log,
            food_item=plan.food_item,
            recipe=plan.recipe,
            combo=plan.combo,
            name=plan.name,
            servings=1,
            calories=plan.calories,
            protein=plan.protein,
            carbs=plan.carbs,
            fat=plan.fat,
            source="manual",
        )
        return Response({"detail": "Planned meal logged."}, status=status.HTTP_201_CREATED)
