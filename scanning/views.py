from rest_framework import status
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import (
    BarcodeScanResultSerializer,
    ImageScanResultSerializer,
    VoiceScanResultSerializer,
)
from .utils import analyze_food_image, log_scan_attempt, lookup_barcode, parse_voice_input


class ImageScanView(APIView):
    """POST /scan/image/ — upload food image for AI detection."""

    parser_classes = [MultiPartParser]

    def post(self, request):
        image = request.FILES.get("image")
        if not image:
            return Response(
                {"detail": "No image provided."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        result = analyze_food_image(image)
        scan_log = log_scan_attempt(
            user=request.user,
            scan_type="camera",
            raw_response=result,
            detected_food=result.get("detected_food", ""),
            confidence=result.get("confidence"),
        )
        result["scan_log_id"] = str(scan_log.id)
        return Response(ImageScanResultSerializer(result).data)


class BarcodeScanView(APIView):
    """POST /scan/barcode/ — lookup food by barcode."""

    def post(self, request):
        barcode = request.data.get("barcode", "")
        if not barcode:
            return Response(
                {"detail": "No barcode provided."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        result = lookup_barcode(barcode, user=request.user)
        log_scan_attempt(
            user=request.user,
            scan_type="barcode",
            barcode_value=barcode,
            raw_response=result,
            detected_food=result["food_item"]["name"] if result.get("found") else "",
            was_accepted=result.get("found", False),
        )
        return Response(BarcodeScanResultSerializer(result).data)


class VoiceScanView(APIView):
    """POST /scan/voice/ — parse voice transcription into food items."""

    def post(self, request):
        transcription = request.data.get("transcription", "")
        if not transcription:
            return Response(
                {"detail": "No transcription provided."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        items = parse_voice_input(transcription)
        total_calories = sum(item.get("calories", 0) for item in items)
        data = {"items": items, "total_calories": total_calories}
        return Response(VoiceScanResultSerializer(data).data)
