from rest_framework import serializers

from .models import AuthorizedNetworkRange, DiscoveredDevice, DiscoveryScan


class NetworkRangeSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuthorizedNetworkRange
        fields = ['id', 'name', 'cidr', 'description', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']


class DiscoveryScanSerializer(serializers.ModelSerializer):
    initiated_by_name = serializers.CharField(source='initiated_by.get_full_name', read_only=True)

    class Meta:
        model = DiscoveryScan
        fields = [
            'id', 'network_range', 'cidr', 'status', 'initiated_by', 'initiated_by_name',
            'devices_found', 'started_at', 'completed_at', 'error_message', 'created_at',
        ]
        read_only_fields = fields


class DiscoveredDeviceSerializer(serializers.ModelSerializer):
    class Meta:
        model = DiscoveredDevice
        fields = [
            'id', 'scan', 'ip_address', 'hostname', 'mac_address', 'device_type_guess',
            'is_reachable', 'detected_protocol', 'review_status', 'registered_device',
            'discovered_at',
        ]
        read_only_fields = ['id', 'discovered_at']


class StartScanSerializer(serializers.Serializer):
    cidr = serializers.CharField(max_length=50)
    network_range = serializers.IntegerField(required=False, allow_null=True)
