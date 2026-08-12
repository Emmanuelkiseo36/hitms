from django.http import HttpResponse
from django.utils import timezone
import io
import qrcode
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import log_audit
from apps.core.permissions import permission_required

from .models import Device, DeviceStatusHistory, DeviceType, Supplier
from .serializers import (
    DeviceCreateSerializer,
    DeviceDetailSerializer,
    DeviceListSerializer,
    DeviceTypeSerializer,
    DuplicateCheckSerializer,
    GenerateAssetIdSerializer,
    SupplierSerializer,
)
from .services import check_duplicates, generate_asset_id


class DeviceTypeViewSet(viewsets.ModelViewSet):
    queryset = DeviceType.objects.all()
    serializer_class = DeviceTypeSerializer
    search_fields = ['name', 'code']
    permission_classes = [permission_required('devices.manage_types')]

    def perform_destroy(self, instance):
        if instance.is_system:
            from rest_framework.exceptions import ValidationError
            raise ValidationError('System device types cannot be deleted.')
        instance.is_active = False
        instance.save()


class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    search_fields = ['name', 'email']
    permission_classes = [permission_required('devices.create')]


class DeviceViewSet(viewsets.ModelViewSet):
    queryset = Device.objects.select_related(
        'device_type', 'department', 'building', 'floor', 'room',
        'assigned_user', 'supplier', 'created_by',
    ).filter(deleted_at__isnull=True)
    search_fields = [
        'asset_id', 'name', 'hostname', 'ip_address', 'serial_number',
        'department__name', 'device_type__name',
    ]
    filterset_fields = [
        'status', 'device_type', 'department', 'criticality',
        'monitoring_enabled', 'is_demo', 'lifecycle_status',
    ]
    ordering_fields = ['asset_id', 'name', 'created_at', 'status', 'last_seen_at']

    def get_serializer_class(self):
        if self.action == 'list':
            return DeviceListSerializer
        if self.action == 'create':
            return DeviceCreateSerializer
        return DeviceDetailSerializer

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [permission_required('devices.view')()]
        if self.action == 'create':
            return [permission_required('devices.create')()]
        if self.action in ('update', 'partial_update', 'retire'):
            return [permission_required('devices.edit')()]
        if self.action == 'destroy':
            return [permission_required('devices.delete')()]
        if self.action in ('generate_asset_id', 'check_duplicate'):
            return [permission_required('devices.create')()]
        from rest_framework.permissions import IsAuthenticated
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        device = serializer.save()
        log_audit(
            user=self.request.user,
            action='DEVICE_CREATE',
            resource='device',
            resource_id=device.asset_id,
            ip_address=self.request.META.get('REMOTE_ADDR'),
            after_value={'asset_id': device.asset_id, 'name': device.name},
        )

    def perform_update(self, serializer):
        old_status = serializer.instance.status
        device = serializer.save()
        if old_status != device.status:
            DeviceStatusHistory.objects.create(
                device=device,
                previous_status=old_status,
                new_status=device.status,
                changed_by=self.request.user,
                reason='Manual update',
            )
        log_audit(
            user=self.request.user,
            action='DEVICE_UPDATE',
            resource='device',
            resource_id=device.asset_id,
            ip_address=self.request.META.get('REMOTE_ADDR'),
        )

    def perform_destroy(self, instance):
        instance.deleted_at = timezone.now()
        instance.status = Device.Status.RETIRED
        instance.lifecycle_status = Device.AssetLifecycle.DISPOSED
        instance.monitoring_enabled = False
        instance.save()
        log_audit(
            user=self.request.user,
            action='DEVICE_DELETE',
            resource='device',
            resource_id=instance.asset_id,
            ip_address=self.request.META.get('REMOTE_ADDR'),
        )

    @action(detail=True, methods=['post'])
    def retire(self, request, pk=None):
        device = self.get_object()
        old_status = device.status
        device.status = Device.Status.RETIRED
        device.lifecycle_status = Device.AssetLifecycle.RETIRED
        device.monitoring_enabled = False
        device.save()
        DeviceStatusHistory.objects.create(
            device=device,
            previous_status=old_status,
            new_status=device.status,
            changed_by=request.user,
            reason=request.data.get('reason', 'Device retired'),
        )
        log_audit(
            user=request.user,
            action='DEVICE_RETIRE',
            resource='device',
            resource_id=device.asset_id,
            ip_address=request.META.get('REMOTE_ADDR'),
        )
        return Response(DeviceDetailSerializer(device).data)

    @action(detail=False, methods=['post'], url_path='generate-asset-id')
    def generate_asset_id(self, request):
        serializer = GenerateAssetIdSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        device_type = serializer.validated_data['device_type']
        asset_id = generate_asset_id(device_type.id)
        return Response({'asset_id': asset_id})

    @action(detail=False, methods=['get'], url_path='check-duplicate')
    def check_duplicate(self, request):
        serializer = DuplicateCheckSerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        warnings = check_duplicates(**serializer.validated_data)
        return Response({'warnings': warnings, 'has_duplicates': len(warnings) > 0})

    @action(detail=True, methods=['get'], url_path='qr-code')
    def qr_code(self, request, pk=None):
        device = self.get_object()
        scan_url = f'HITMS:{device.qr_identifier}'
        img = qrcode.make(scan_url)
        buf = io.BytesIO()
        img.save(buf, format='PNG')
        buf.seek(0)
        response = HttpResponse(buf.getvalue(), content_type='image/png')
        response['Content-Disposition'] = f'attachment; filename="{device.asset_id}-qr.png"'
        return response

    @action(detail=True, methods=['post'], url_path='regenerate-qr')
    def regenerate_qr(self, request, pk=None):
        import uuid
        device = self.get_object()
        device.qr_identifier = uuid.uuid4()
        device.save(update_fields=['qr_identifier'])
        return Response({'qr_identifier': str(device.qr_identifier)})


class DeviceQRScanView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, qr_identifier):
        device = Device.objects.filter(qr_identifier=qr_identifier, deleted_at__isnull=True).first()
        if not device:
            return Response({'error': 'not_found'}, status=status.HTTP_404_NOT_FOUND)
        if not request.user.has_permission('devices.view'):
            return Response({'error': 'forbidden'}, status=status.HTTP_403_FORBIDDEN)
        return Response(DeviceDetailSerializer(device).data)
