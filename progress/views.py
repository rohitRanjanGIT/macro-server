from datetime import date, datetime

from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Streak
from .serializers import (
    InsightSerializer,
    StreakResponseSerializer,
    SummarySerializer,
    TrendResponseSerializer,
)
from .utils import (
    compute_summary_stats,
    generate_insights,
    get_trend_data,
    get_week_status,
)


def _parse_date(date_str: str | None) -> date:
    if date_str:
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    return date.today()


class StreakView(APIView):
    """GET /progress/streak/"""

    def get(self, request):
        streak, _ = Streak.objects.get_or_create(user=request.user)
        ref = _parse_date(request.query_params.get("date"))
        week = get_week_status(request.user, ref)
        data = {
            "current_streak": streak.current_streak,
            "longest_streak": streak.longest_streak,
            "last_active_date": streak.last_active_date,
            "week_status": week,
        }
        return Response(StreakResponseSerializer(data).data)


class TrendsView(APIView):
    """GET /progress/trends/?period=weekly&date=2026-04-10"""

    def get(self, request):
        period = request.query_params.get("period", "weekly")
        ref = _parse_date(request.query_params.get("date"))
        trend_data = get_trend_data(request.user, period, ref)
        data = {"period": period, "data": trend_data}
        return Response(TrendResponseSerializer(data).data)


class SummaryView(APIView):
    """GET /progress/summary/?period=weekly"""

    def get(self, request):
        period = request.query_params.get("period", "weekly")
        ref = _parse_date(request.query_params.get("date"))
        stats = compute_summary_stats(request.user, period, ref)
        return Response(SummarySerializer(stats).data)


class InsightsView(APIView):
    """GET /progress/insights/?period=weekly"""

    def get(self, request):
        period = request.query_params.get("period", "weekly")
        insights = generate_insights(request.user, period)
        return Response(InsightSerializer(insights, many=True).data)
