from django.urls import path
from . import views

urlpatterns = [
    path("image/", views.ImageScanView.as_view(), name="scan-image"),
    path("barcode/", views.BarcodeScanView.as_view(), name="scan-barcode"),
    path("voice/", views.VoiceScanView.as_view(), name="scan-voice"),
]
