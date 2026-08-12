from rest_framework import serializers

from apps.devices.models import Device

from .models import (
    AgentHeartbeat,
    DeviceMetric,
    EnrollmentToken,
    MonitoringAgent,
    MonitoringConfig,
    SnmpCredential,
    SnmpPollLog,
)


class EnrollmentTokenSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    is_valid_token = serializers.SerializerMethodField()

    class Meta:
        model = EnrollmentToken
        fields = [
            'id', 'label', 'expires_at', 'used_at', 'is_revoked',
            'created_by', 'created_by_name', 'created_at', 'is_valid_token',
        ]
        read_only_fields = ['id', 'used_at', 'created_by', 'created_at']


class CreateEnrollmentTokenSerializer(serializers.Serializer):
    label = serializers.CharField(required=False, allow_blank=True, max_length=200)


class AgentRegisterSerializer(serializers.Serializer):
    enrollment_token = serializers.CharField()
    hostname = serializers.CharField(max_length=255)
    os_name = serializers.CharField(required=False, allow_blank=True)
    os_version = serializers.CharField(required=False, allow_blank=True)
    ip_address = serializers.IPAddressField(required=False, allow_null=True)
    mac_address = serializers.CharField(required=False, allow_blank=True)
    agent_version = serializers.CharField(required=False, default='1.0.0')
    cpu_info = serializers.CharField(required=False, allow_blank=True)
    ram_total_mb = serializers.IntegerField(required=False, allow_null=True)
    storage_total_gb = serializers.FloatField(required=False, allow_null=True)


class AgentStatusSerializer(serializers.Serializer):
    agent_uuid = serializers.UUIDField()
    status = serializers.CharField()
    device_id = serializers.IntegerField(allow_null=True)
    monitoring_enabled = serializers.BooleanField()


class MonitoringAgentSerializer(serializers.ModelSerializer):
    device_asset_id = serializers.CharField(source='device.asset_id', read_only=True)
    device_name = serializers.CharField(source='device.name', read_only=True)

    class Meta:
        model = MonitoringAgent
        fields = [
            'id', 'agent_uuid', 'status', 'hostname', 'os_name', 'os_version',
            'ip_address', 'mac_address', 'agent_version', 'cpu_info',
            'ram_total_mb', 'storage_total_gb', 'device', 'device_asset_id',
            'device_name', 'last_heartbeat_at', 'approved_at', 'rejected_reason',
            'created_at',
        ]
        read_only_fields = [
            'id', 'agent_uuid', 'status', 'hostname', 'os_name', 'os_version',
            'ip_address', 'mac_address', 'agent_version', 'cpu_info',
            'ram_total_mb', 'storage_total_gb', 'device', 'device_asset_id',
            'device_name', 'last_heartbeat_at', 'approved_at', 'rejected_reason',
            'created_at',
        ]


class ApproveAgentSerializer(serializers.Serializer):
    device_type = serializers.IntegerField()
    name = serializers.CharField(required=False, allow_blank=True)
    asset_id = serializers.CharField(required=False, allow_blank=True)
    department = serializers.IntegerField(required=False, allow_null=True)
    building = serializers.IntegerField(required=False, allow_null=True)
    floor = serializers.IntegerField(required=False, allow_null=True)
    room = serializers.IntegerField(required=False, allow_null=True)
    monitoring_interval = serializers.IntegerField(required=False, default=60)


class RejectAgentSerializer(serializers.Serializer):
    reason = serializers.CharField(required=False, allow_blank=True)


class HeartbeatSerializer(serializers.Serializer):
    agent_version = serializers.CharField(required=False, allow_blank=True)
    ip_address = serializers.IPAddressField(required=False, allow_null=True)


class MetricsSerializer(serializers.Serializer):
    recorded_at = serializers.DateTimeField(required=False)
    cpu_usage = serializers.FloatField(min_value=0, max_value=100)
    cpu_avg = serializers.FloatField(required=False, allow_null=True)
    cpu_max = serializers.FloatField(required=False, allow_null=True)
    ram_total_mb = serializers.FloatField(min_value=0)
    ram_used_mb = serializers.FloatField(min_value=0)
    ram_percent = serializers.FloatField(min_value=0, max_value=100)
    disk_total_gb = serializers.FloatField(min_value=0)
    disk_used_gb = serializers.FloatField(min_value=0)
    disk_free_gb = serializers.FloatField(required=False, allow_null=True)
    disk_percent = serializers.FloatField(min_value=0, max_value=100)
    network_upload_bytes = serializers.IntegerField(required=False, default=0)
    network_download_bytes = serializers.IntegerField(required=False, default=0)
    network_total_bytes = serializers.IntegerField(required=False, default=0)
    uptime_seconds = serializers.IntegerField(required=False, default=0)


class DeviceMetricSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeviceMetric
        fields = [
            'id', 'recorded_at', 'cpu_usage', 'cpu_avg', 'cpu_max',
            'ram_total_mb', 'ram_used_mb', 'ram_percent',
            'disk_total_gb', 'disk_used_gb', 'disk_free_gb', 'disk_percent',
            'network_upload_bytes', 'network_download_bytes', 'network_total_bytes',
            'uptime_seconds',
        ]


class MonitoringConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = MonitoringConfig
        fields = ['heartbeat_warning_intervals', 'heartbeat_offline_intervals', 'metrics_retention_days']


class SnmpCredentialSerializer(serializers.ModelSerializer):
    device_name = serializers.CharField(source='device.name', read_only=True)
    asset_id = serializers.CharField(source='device.asset_id', read_only=True)
    community = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = SnmpCredential
        fields = [
            'id', 'device', 'device_name', 'asset_id', 'name', 'version',
            'port', 'is_active', 'last_poll_at', 'last_poll_status',
            'community', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'last_poll_at', 'last_poll_status', 'created_at', 'updated_at']

    def create(self, validated_data):
        validated_data.pop('community', None)
        validated_data.setdefault('community_encrypted', '')
        return super().create(validated_data)

    def update(self, instance, validated_data):
        validated_data.pop('community', None)
        return super().update(instance, validated_data)


class SnmpPollLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = SnmpPollLog
        fields = ['id', 'device', 'polled_at', 'success', 'sys_name', 'sys_uptime', 'error_message']
