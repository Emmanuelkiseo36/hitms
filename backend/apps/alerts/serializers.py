from rest_framework import serializers

from .models import Alert, AlertRule, Notification


class AlertRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlertRule
        fields = [
            'id', 'name', 'rule_type', 'threshold', 'severity',
            'is_enabled', 'applies_to_criticality', 'description',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class AlertListSerializer(serializers.ModelSerializer):
    device_name = serializers.CharField(source='device.name', read_only=True)
    device_asset_id = serializers.CharField(source='device.asset_id', read_only=True)

    class Meta:
        model = Alert
        fields = [
            'id', 'alert_id', 'device', 'device_name', 'device_asset_id',
            'title', 'message', 'severity', 'status', 'triggered_at',
            'acknowledged_at', 'resolved_at', 'metric_value',
        ]


class AlertDetailSerializer(serializers.ModelSerializer):
    device_name = serializers.CharField(source='device.name', read_only=True)
    device_asset_id = serializers.CharField(source='device.asset_id', read_only=True)
    acknowledged_by_name = serializers.CharField(source='acknowledged_by.get_full_name', read_only=True)
    resolved_by_name = serializers.CharField(source='resolved_by.get_full_name', read_only=True)
    rule_name = serializers.CharField(source='rule.name', read_only=True)

    class Meta:
        model = Alert
        fields = [
            'id', 'alert_id', 'device', 'device_name', 'device_asset_id',
            'rule', 'rule_name', 'title', 'message', 'severity', 'status',
            'triggered_at', 'acknowledged_at', 'resolved_at', 'closed_at',
            'acknowledged_by', 'acknowledged_by_name',
            'resolved_by', 'resolved_by_name', 'resolution_notes', 'metric_value',
        ]


class ResolveAlertSerializer(serializers.Serializer):
    resolution_notes = serializers.CharField(required=False, allow_blank=True)


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'notification_type', 'title', 'message', 'is_read', 'alert', 'created_at']
        read_only_fields = fields
