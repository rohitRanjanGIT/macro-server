import uuid
from datetime import date

from django.conf import settings
from django.db import models


class WaterLog(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="water_logs"
    )
    date = models.DateField(default=date.today, db_index=True)
    glasses = models.IntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "water_logs"
        unique_together = ("user", "date")

    def __str__(self):
        return f"{self.user} - {self.date} - {self.glasses} glasses"
