from rest_framework import serializers
from .models import WaterLog


class WaterLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = WaterLog
        fields = ["id", "date", "glasses", "updated_at"]
        read_only_fields = ["id", "updated_at"]
