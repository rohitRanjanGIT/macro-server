from rest_framework import serializers


class WeekStatusSerializer(serializers.Serializer):
    date = serializers.CharField()
    logged = serializers.BooleanField()


class StreakResponseSerializer(serializers.Serializer):
    current_streak = serializers.IntegerField()
    longest_streak = serializers.IntegerField()
    last_active_date = serializers.DateField(allow_null=True)
    week_status = WeekStatusSerializer(many=True)


class TrendDataPointSerializer(serializers.Serializer):
    date = serializers.CharField()
    calories = serializers.IntegerField()
    protein = serializers.FloatField()
    carbs = serializers.FloatField()
    fat = serializers.FloatField()
    target = serializers.IntegerField()


class TrendResponseSerializer(serializers.Serializer):
    period = serializers.CharField()
    data = TrendDataPointSerializer(many=True)


class DayStatSerializer(serializers.Serializer):
    date = serializers.CharField()
    calories = serializers.IntegerField()


class SummarySerializer(serializers.Serializer):
    avg_calories = serializers.IntegerField()
    days_on_target = serializers.IntegerField()
    best_day = DayStatSerializer(allow_null=True)
    worst_day = DayStatSerializer(allow_null=True)
    total_days = serializers.IntegerField()


class InsightSerializer(serializers.Serializer):
    type = serializers.CharField()
    title = serializers.CharField()
    message = serializers.CharField()
