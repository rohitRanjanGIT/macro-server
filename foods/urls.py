from django.urls import include, path
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"", views.FoodItemViewSet, basename="fooditem")

urlpatterns = [
    path("barcode/<str:code>/", views.FoodBarcodeView.as_view(), name="food-barcode"),
    path("recent/", views.RecentFoodsView.as_view(), name="food-recent"),
    path("", include(router.urls)),
]
