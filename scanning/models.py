import uuid

from django.conf import settings
from django.db import models


class FoodScanLog(models.Model):
    SCAN_TYPE_CHOICES = [
        ("camera", "Camera"),
        ("barcode", "Barcode"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="scan_logs"
    )
    scan_type = models.CharField(max_length=15, choices=SCAN_TYPE_CHOICES)
    image_url = models.URLField(blank=True, default="")
    barcode_value = models.CharField(max_length=50, blank=True, default="")
    raw_response = models.JSONField(default=dict, blank=True)
    detected_food = models.CharField(max_length=200, blank=True, default="")
    confidence = models.DecimalField(
        max_digits=3, decimal_places=2, null=True, blank=True
    )
    was_accepted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "food_scan_logs"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.scan_type} - {self.detected_food or 'unknown'}"
