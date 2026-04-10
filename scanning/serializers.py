from rest_framework import serializers


class NutritionSerializer(serializers.Serializer):
    calories = serializers.FloatField()
    protein = serializers.FloatField()
    carbs = serializers.FloatField()
    fat = serializers.FloatField()


class PortionSerializer(serializers.Serializer):
    amount = serializers.FloatField()
    unit = serializers.CharField()
    grams = serializers.FloatField()


class ImageScanResultSerializer(serializers.Serializer):
    detected_food = serializers.CharField()
    confidence = serializers.FloatField()
    ingredients = serializers.ListField(child=serializers.CharField())
    nutrition = NutritionSerializer()
    portion = PortionSerializer()
    scan_log_id = serializers.UUIDField(required=False)


class BarcodeScanResultSerializer(serializers.Serializer):
    found = serializers.BooleanField()
    food_item = serializers.DictField(allow_null=True)


class VoiceParsedItemSerializer(serializers.Serializer):
    name = serializers.CharField()
    servings = serializers.FloatField()
    calories = serializers.FloatField()
    protein = serializers.FloatField()
    carbs = serializers.FloatField()
    fat = serializers.FloatField()


class VoiceScanResultSerializer(serializers.Serializer):
    items = VoiceParsedItemSerializer(many=True)
    total_calories = serializers.FloatField()
