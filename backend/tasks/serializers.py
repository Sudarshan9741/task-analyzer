from datetime import date
from rest_framework import serializers


class TaskInputSerializer(serializers.Serializer):
    id = serializers.IntegerField(required=False)
    title = serializers.CharField()
    due_date = serializers.DateField(required=False, allow_null=True)
    estimated_hours = serializers.IntegerField()
    importance = serializers.IntegerField()
    dependencies = serializers.ListField(
        child=serializers.IntegerField(), required=False, allow_empty=True
    )

    def validate_estimated_hours(self, value):
        if value < 0:
            raise serializers.ValidationError("estimated_hours must be non-negative")
        return value

    def validate_importance(self, value):
        if value < 1 or value > 10:
            raise serializers.ValidationError("importance must be between 1 and 10")
        return value


class WeightsSerializer(serializers.Serializer):
    urgency_weight = serializers.FloatField(required=False, default=0.4)
    importance_weight = serializers.FloatField(required=False, default=0.4)
    effort_weight = serializers.FloatField(required=False, default=0.1)
    dependency_weight = serializers.FloatField(required=False, default=0.1)

    def validate(self, attrs):
        total = (
            attrs.get("urgency_weight", 0.4)
            + attrs.get("importance_weight", 0.4)
            + attrs.get("effort_weight", 0.1)
            + attrs.get("dependency_weight", 0.1)
        )
        return attrs


class TaskOutputSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    title = serializers.CharField()
    due_date = serializers.DateField(allow_null=True)
    estimated_hours = serializers.IntegerField()
    importance = serializers.IntegerField()
    dependencies = serializers.ListField(child=serializers.IntegerField())
    score = serializers.FloatField()
    priority = serializers.CharField()
    explanation = serializers.CharField()

