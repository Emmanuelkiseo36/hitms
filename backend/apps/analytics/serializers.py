from rest_framework import serializers

from .models import MaintenancePrediction, MetricAnomaly


class MetricAnomalySerializer(serializers.ModelSerializer):
    device_name = serializers.CharField(source='device.name', read_only=True)
    asset_id = serializers.CharField(source='device.asset_id', read_only=True)

    class Meta:
        model = MetricAnomaly
        fields = [
            'id', 'device', 'device_name', 'asset_id', 'metric_type', 'detected_at',
            'observed_value', 'expected_value', 'deviation_score', 'severity',
            'status', 'message', 'created_at',
        ]
        read_only_fields = fields


class MaintenancePredictionSerializer(serializers.ModelSerializer):
    device_name = serializers.CharField(source='device.name', read_only=True)
    asset_id = serializers.CharField(source='device.asset_id', read_only=True)

    class Meta:
        model = MaintenancePrediction
        fields = [
            'id', 'device', 'device_name', 'asset_id', 'predicted_issue',
            'confidence', 'predicted_date', 'basis', 'is_active', 'created_at',
        ]
