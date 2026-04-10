from datetime import date

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import WaterLog
from .serializers import WaterLogSerializer


class WaterLogView(APIView):
    """GET /water/?date=... — get water log.
    PUT /water/ — set water glasses for a date.
    """

    def get(self, request):
        query_date = request.query_params.get("date", str(date.today()))
        log, _ = WaterLog.objects.get_or_create(
            user=request.user, date=query_date
        )
        return Response(WaterLogSerializer(log).data)

    def put(self, request):
        log_date = request.data.get("date", str(date.today()))
        glasses = request.data.get("glasses", 0)
        log, _ = WaterLog.objects.update_or_create(
            user=request.user,
            date=log_date,
            defaults={"glasses": glasses},
        )
        return Response(WaterLogSerializer(log).data)


class WaterIncrementView(APIView):
    """PATCH /water/increment/ — add 1 glass for today."""

    def patch(self, request):
        log, _ = WaterLog.objects.get_or_create(
            user=request.user, date=date.today()
        )
        log.glasses += 1
        log.save(update_fields=["glasses", "updated_at"])
        return Response(WaterLogSerializer(log).data)
