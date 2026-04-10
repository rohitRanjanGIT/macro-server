from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from core.permissions import IsOwnerOrReadOnly
from .models import FoodItem
from .serializers import FoodItemCreateSerializer, FoodItemListSerializer, FoodItemSerializer
from .utils import create_food_from_barcode, get_recent_foods, lookup_barcode_external, search_foods


class FoodItemViewSet(viewsets.ModelViewSet):
    """CRUD for food items. System foods are read-only."""

    queryset = FoodItem.objects.all()
    permission_classes = [IsOwnerOrReadOnly]

    def get_serializer_class(self):
        if self.action == "create":
            return FoodItemCreateSerializer
        if self.action == "list":
            return FoodItemListSerializer
        return FoodItemSerializer

    def get_queryset(self):
        qs = search_foods(
            query=self.request.query_params.get("search", ""),
            tags=self.request.query_params.get("tags", "").split(",")
            if self.request.query_params.get("tags")
            else None,
            source=self.request.query_params.get("source"),
            user=self.request.user,
        )
        return qs


class FoodBarcodeView(APIView):
    """GET /foods/barcode/<code>/ — lookup food by barcode."""

    def get(self, request, code):
        # Check local DB first
        try:
            food = FoodItem.objects.get(barcode=code)
            return Response(FoodItemSerializer(food).data)
        except FoodItem.DoesNotExist:
            pass

        # Fallback to external API
        barcode_data = lookup_barcode_external(code)
        if barcode_data is None:
            return Response(
                {"detail": "Barcode not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        food = create_food_from_barcode(barcode_data, request.user)
        return Response(FoodItemSerializer(food).data, status=status.HTTP_201_CREATED)


class RecentFoodsView(APIView):
    """GET /foods/recent/ — user's recently logged foods."""

    def get(self, request):
        foods = get_recent_foods(request.user)
        return Response(FoodItemListSerializer(foods, many=True).data)
