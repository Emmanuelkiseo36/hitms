from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import log_audit
from apps.core.permissions import permission_required
from apps.devices.models import Device
from apps.devices.serializers import DeviceDetailSerializer
from apps.devices.services import generate_asset_id

from .models import AuthorizedNetworkRange, DiscoveredDevice, DiscoveryScan, run_discovery_scan
from .serializers import (
    DiscoveredDeviceSerializer,
    DiscoveryScanSerializer,
    NetworkRangeSerializer,
    StartScanSerializer,
)


class NetworkRangeViewSet(viewsets.ModelViewSet):
    queryset = AuthorizedNetworkRange.objects.all()
    serializer_class = NetworkRangeSerializer
    permission_classes = [permission_required('devices.create')]


class DiscoveryScanViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = DiscoveryScan.objects.select_related('initiated_by').all()
    serializer_class = DiscoveryScanSerializer
    permission_classes = [permission_required('devices.view')]

    @action(detail=False, methods=['post'])
    def start(self, request):
        if not request.user.has_permission('devices.create'):
            return Response({'error': 'forbidden'}, status=403)
        serializer = StartScanSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        scan = DiscoveryScan.objects.create(
            cidr=data['cidr'],
            network_range_id=data.get('network_range'),
            initiated_by=request.user,
        )
        run_discovery_scan(scan)

        log_audit(
            user=request.user,
            action='DISCOVERY_SCAN',
            resource='discovery_scan',
            resource_id=str(scan.id),
            ip_address=request.META.get('REMOTE_ADDR'),
            after_value={'cidr': data['cidr'], 'found': scan.devices_found},
        )
        return Response(DiscoveryScanSerializer(scan).data)


class DiscoveredDeviceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = DiscoveredDevice.objects.select_related('scan').all()
    serializer_class = DiscoveredDeviceSerializer
    filterset_fields = ['scan', 'review_status']
    permission_classes = [permission_required('devices.view')]

    @action(detail=True, methods=['post'])
    def register(self, request, pk=None):
        discovered = self.get_object()
        if discovered.review_status == DiscoveredDevice.ReviewStatus.REGISTERED:
            return Response({'error': 'already_registered'}, status=400)

        device_type_id = request.data.get('device_type')
        if not device_type_id:
            return Response({'error': 'device_type required'}, status=400)

        from apps.devices.models import DeviceType
        device_type = DeviceType.objects.get(id=device_type_id)
        device = Device.objects.create(
            asset_id=generate_asset_id(device_type.id),
            name=discovered.hostname or f'Discovered-{discovered.ip_address}',
            device_type=device_type,
            ip_address=discovered.ip_address,
            hostname=discovered.hostname,
            mac_address=discovered.mac_address,
            monitoring_protocol=Device.MonitoringProtocol.MANUAL,
            registration_source=Device.RegistrationSource.DISCOVERY,
            status=Device.Status.UNKNOWN,
            created_by=request.user,
        )
        discovered.review_status = DiscoveredDevice.ReviewStatus.REGISTERED
        discovered.registered_device = device
        discovered.save()

        return Response(DeviceDetailSerializer(device).data)

    @action(detail=True, methods=['post'])
    def ignore(self, request, pk=None):
        discovered = self.get_object()
        discovered.review_status = DiscoveredDevice.ReviewStatus.IGNORED
        discovered.save()
        return Response(DiscoveredDeviceSerializer(discovered).data)
