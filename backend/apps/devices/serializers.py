from rest_framework import serializers

from .models import Device, DeviceType, Supplier
from .services import check_duplicates, generate_asset_id


class DeviceTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeviceType
        fields = [
            'id', 'name', 'code', 'description', 'asset_prefix',
            'is_system', 'is_active', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = [
            'id', 'name', 'contact_name', 'email', 'phone',
            'address', 'website', 'notes', 'is_active',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class DeviceListSerializer(serializers.ModelSerializer):
    device_type_name = serializers.CharField(source='device_type.name', read_only=True)
    department_name = serializers.CharField(source='department.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Device
        fields = [
            'id', 'asset_id', 'name', 'device_type', 'device_type_name',
            'department', 'department_name', 'ip_address', 'hostname',
            'status', 'status_display', 'criticality', 'monitoring_enabled',
            'last_seen_at', 'is_demo', 'created_at',
        ]


class DeviceDetailSerializer(serializers.ModelSerializer):
    device_type_name = serializers.CharField(source='device_type.name', read_only=True)
    department_name = serializers.CharField(source='department.name', read_only=True)
    building_name = serializers.CharField(source='building.name', read_only=True)
    floor_name = serializers.CharField(source='floor.name', read_only=True)
    room_name = serializers.CharField(source='room.name', read_only=True)
    assigned_user_name = serializers.CharField(source='assigned_user.get_full_name', read_only=True)
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    duplicate_warnings = serializers.SerializerMethodField()

    class Meta:
        model = Device
        fields = [
            'id', 'asset_id', 'name', 'device_type', 'device_type_name',
            'manufacturer', 'model', 'serial_number', 'description',
            'ip_address', 'mac_address', 'hostname', 'network_segment', 'monitoring_protocol',
            'department', 'department_name', 'building', 'building_name',
            'floor', 'floor_name', 'room', 'room_name',
            'assigned_user', 'assigned_user_name',
            'purchase_date', 'purchase_price', 'supplier', 'supplier_name',
            'warranty_start', 'warranty_expiry',
            'status', 'condition', 'criticality', 'lifecycle_status',
            'monitoring_enabled', 'monitoring_interval',
            'registration_source', 'is_demo', 'last_seen_at',
            'created_by', 'created_by_name', 'created_at', 'updated_at',
            'duplicate_warnings',
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at', 'last_seen_at']

    def get_duplicate_warnings(self, obj):
        return check_duplicates(
            asset_id=obj.asset_id,
            serial_number=obj.serial_number,
            hostname=obj.hostname,
            mac_address=obj.mac_address,
            exclude_id=obj.id,
        )


class DeviceCreateSerializer(serializers.ModelSerializer):
    auto_generate_asset_id = serializers.BooleanField(default=True, write_only=True)
    confirm_duplicates = serializers.BooleanField(default=False, write_only=True)
    asset_id = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = Device
        fields = [
            'asset_id', 'auto_generate_asset_id', 'confirm_duplicates',
            'name', 'device_type', 'manufacturer', 'model', 'serial_number', 'description',
            'ip_address', 'mac_address', 'hostname', 'network_segment', 'monitoring_protocol',
            'department', 'building', 'floor', 'room', 'assigned_user',
            'purchase_date', 'purchase_price', 'supplier',
            'warranty_start', 'warranty_expiry',
            'status', 'condition', 'criticality', 'lifecycle_status',
            'monitoring_enabled', 'monitoring_interval',
        ]

    def validate(self, attrs):
        auto_gen = attrs.pop('auto_generate_asset_id', True)
        confirm = attrs.pop('confirm_duplicates', False)
        device_type = attrs.get('device_type')

        if auto_gen and not attrs.get('asset_id'):
            if device_type:
                attrs['asset_id'] = generate_asset_id(device_type.id)
        elif not attrs.get('asset_id'):
            raise serializers.ValidationError({'asset_id': 'Asset ID is required when auto-generation is disabled.'})

        warnings = check_duplicates(
            asset_id=attrs.get('asset_id'),
            serial_number=attrs.get('serial_number'),
            hostname=attrs.get('hostname'),
            mac_address=attrs.get('mac_address'),
        )
        errors = [w for w in warnings if w['severity'] == 'error']
        if errors:
            raise serializers.ValidationError({e['field']: e['message'] for e in errors})

        warn_only = [w for w in warnings if w['severity'] == 'warning']
        if warn_only and not confirm:
            raise serializers.ValidationError({
                'duplicate_warnings': warn_only,
                'message': 'Potential duplicates detected. Set confirm_duplicates=true to proceed.',
            })

        attrs['_duplicate_warnings'] = warn_only
        return attrs

    def create(self, validated_data):
        validated_data.pop('_duplicate_warnings', None)
        validated_data['created_by'] = self.context['request'].user
        validated_data['registration_source'] = Device.RegistrationSource.MANUAL
        return super().create(validated_data)


class GenerateAssetIdSerializer(serializers.Serializer):
    device_type = serializers.PrimaryKeyRelatedField(queryset=DeviceType.objects.filter(is_active=True))


class DuplicateCheckSerializer(serializers.Serializer):
    asset_id = serializers.CharField(required=False, allow_blank=True)
    serial_number = serializers.CharField(required=False, allow_blank=True)
    hostname = serializers.CharField(required=False, allow_blank=True)
    mac_address = serializers.CharField(required=False, allow_blank=True)
    exclude_id = serializers.IntegerField(required=False)
