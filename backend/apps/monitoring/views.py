from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import log_audit
from apps.core.permissions import permission_required
from apps.devices.models import Device
from apps.devices.serializers import DeviceDetailSerializer

from .authentication import AgentAuthentication
from .models import DeviceMetric, EnrollmentToken, MonitoringAgent, MonitoringConfig, SnmpCredential, generate_agent_key
from .permissions import IsActiveAgent, IsPendingOrActiveAgent
from .serializers import (
    AgentRegisterSerializer,
    AgentStatusSerializer,
    ApproveAgentSerializer,
    CreateEnrollmentTokenSerializer,
    DeviceMetricSerializer,
    EnrollmentTokenSerializer,
    HeartbeatSerializer,
    MetricsSerializer,
    MonitoringAgentSerializer,
    MonitoringConfigSerializer,
    RejectAgentSerializer,
    SnmpCredentialSerializer,
    SnmpPollLogSerializer,
)
from .services import approve_agent, process_heartbeat, process_metrics, reject_agent
from .snmp_crypto import encrypt_value
from .snmp_service import poll_all_snmp_devices, poll_snmp_device


class AgentRegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = AgentRegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            token = EnrollmentToken.objects.get(token=data['enrollment_token'])
        except EnrollmentToken.DoesNotExist:
            return Response(
                {'error': 'invalid_token', 'message': 'Invalid enrollment token.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not token.is_valid():
            return Response(
                {'error': 'expired_token', 'message': 'Enrollment token is expired or already used.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        raw_key = generate_agent_key()
        agent = MonitoringAgent.objects.create(
            hostname=data['hostname'],
            os_name=data.get('os_name', ''),
            os_version=data.get('os_version', ''),
            ip_address=data.get('ip_address'),
            mac_address=data.get('mac_address', ''),
            agent_version=data.get('agent_version', '1.0.0'),
            cpu_info=data.get('cpu_info', ''),
            ram_total_mb=data.get('ram_total_mb'),
            storage_total_gb=data.get('storage_total_gb'),
            enrollment_token=token,
            status=MonitoringAgent.Status.PENDING,
        )
        agent.set_agent_key(raw_key)
        agent.save()
        token.mark_used()

        return Response({
            'agent_uuid': str(agent.agent_uuid),
            'agent_key': raw_key,
            'status': agent.status,
            'message': 'Agent registered. Awaiting administrator approval.',
        }, status=status.HTTP_201_CREATED)


class AgentStatusView(APIView):
    authentication_classes = [AgentAuthentication]
    permission_classes = [IsPendingOrActiveAgent]
    throttle_classes = []

    def get(self, request):
        agent = request.user
        return Response(AgentStatusSerializer({
            'agent_uuid': agent.agent_uuid,
            'status': agent.status,
            'device_id': agent.device_id,
            'monitoring_enabled': agent.device.monitoring_enabled if agent.device else False,
        }).data)


class AgentHeartbeatView(APIView):
    authentication_classes = [AgentAuthentication]
    permission_classes = [IsActiveAgent]
    throttle_classes = []

    def post(self, request):
        agent = request.user
        serializer = HeartbeatSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        result = process_heartbeat(
            agent,
            ip_address=str(data['ip_address']) if data.get('ip_address') else None,
            agent_version=data.get('agent_version', ''),
        )
        return Response(result)


class AgentMetricsView(APIView):
    authentication_classes = [AgentAuthentication]
    permission_classes = [IsActiveAgent]
    throttle_classes = []

    def post(self, request):
        agent = request.user
        serializer = MetricsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        metric = process_metrics(agent, serializer.validated_data)
        if not metric:
            return Response({'message': 'Metrics not recorded.'}, status=status.HTTP_400_BAD_REQUEST)
        return Response(DeviceMetricSerializer(metric).data, status=status.HTTP_201_CREATED)


class EnrollmentTokenViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = EnrollmentToken.objects.select_related('created_by').all()
    serializer_class = EnrollmentTokenSerializer
    permission_classes = [permission_required('devices.create')]

    @action(detail=False, methods=['post'])
    def generate(self, request):
        serializer = CreateEnrollmentTokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token_obj, raw = EnrollmentToken.create_token(
            user=request.user,
            label=serializer.validated_data.get('label', ''),
        )
        log_audit(
            user=request.user,
            action='ENROLLMENT_TOKEN_CREATE',
            resource='enrollment_token',
            resource_id=str(token_obj.id),
            ip_address=request.META.get('REMOTE_ADDR'),
        )
        return Response({
            'token': raw,
            'expires_at': token_obj.expires_at,
            'id': token_obj.id,
        }, status=status.HTTP_201_CREATED)


class MonitoringAgentViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MonitoringAgent.objects.select_related('device').all()
    serializer_class = MonitoringAgentSerializer
    filterset_fields = ['status']
    search_fields = ['hostname', 'ip_address', 'mac_address']
    permission_classes = [permission_required('devices.view')]

    def get_queryset(self):
        qs = super().get_queryset()
        status_filter = self.request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter)
        return qs

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        if not request.user.has_permission('devices.create'):
            return Response({'error': 'forbidden'}, status=status.HTTP_403_FORBIDDEN)
        agent = self.get_object()
        serializer = ApproveAgentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            device = approve_agent(agent, request.user, serializer.validated_data)
        except ValueError as e:
            return Response({'error': 'validation_error', 'message': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        log_audit(
            user=request.user,
            action='AGENT_APPROVE',
            resource='monitoring_agent',
            resource_id=str(agent.agent_uuid),
            ip_address=request.META.get('REMOTE_ADDR'),
            after_value={'device_id': device.asset_id},
        )
        return Response({
            'agent': MonitoringAgentSerializer(agent).data,
            'device': DeviceDetailSerializer(device).data,
        })

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        agent = self.get_object()
        serializer = RejectAgentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        reject_agent(agent, request.user, serializer.validated_data.get('reason', ''))
        log_audit(
            user=request.user,
            action='AGENT_REJECT',
            resource='monitoring_agent',
            resource_id=str(agent.agent_uuid),
            ip_address=request.META.get('REMOTE_ADDR'),
        )
        return Response(MonitoringAgentSerializer(agent).data)

    @action(detail=True, methods=['post'])
    def revoke(self, request, pk=None):
        agent = self.get_object()
        agent.status = MonitoringAgent.Status.REVOKED
        agent.save(update_fields=['status', 'updated_at'])
        if agent.device:
            agent.device.monitoring_enabled = False
            agent.device.save(update_fields=['monitoring_enabled'])
        return Response(MonitoringAgentSerializer(agent).data)


class DeviceMetricsView(APIView):
    permission_classes = [permission_required('devices.view')]

    def get(self, request, device_id):
        device = Device.objects.filter(id=device_id, deleted_at__isnull=True).first()
        if not device:
            return Response({'error': 'not_found'}, status=status.HTTP_404_NOT_FOUND)

        hours = int(request.query_params.get('hours', 24))
        since = timezone.now() - timezone.timedelta(hours=hours)
        metrics = DeviceMetric.objects.filter(device=device, recorded_at__gte=since).order_by('recorded_at')[:500]
        return Response(DeviceMetricSerializer(metrics, many=True).data)


class MonitoringConfigView(APIView):
    permission_classes = [permission_required('settings.manage')]

    def get(self, request):
        return Response(MonitoringConfigSerializer(MonitoringConfig.get()).data)

    def put(self, request):
        config = MonitoringConfig.get()
        serializer = MonitoringConfigSerializer(config, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class SnmpCredentialViewSet(viewsets.ModelViewSet):
    queryset = SnmpCredential.objects.select_related('device').all()
    serializer_class = SnmpCredentialSerializer
    permission_classes = [permission_required('settings.manage')]

    def perform_create(self, serializer):
        community = self.request.data.get('community', 'public')
        cred = serializer.save(community_encrypted=encrypt_value(community))
        cred.device.monitoring_protocol = Device.MonitoringProtocol.SNMP
        cred.device.monitoring_enabled = True
        cred.device.save(update_fields=['monitoring_protocol', 'monitoring_enabled'])
        log_audit(
            user=self.request.user,
            action='SNMP_CREDENTIAL_CREATE',
            resource='snmp_credential',
            resource_id=str(cred.id),
            ip_address=self.request.META.get('REMOTE_ADDR'),
        )

    def perform_update(self, serializer):
        community = self.request.data.get('community')
        if community:
            serializer.save(community_encrypted=encrypt_value(community))
        else:
            serializer.save()


class SnmpPollView(APIView):
    permission_classes = [permission_required('settings.manage')]

    def post(self, request):
        device_id = request.data.get('device_id')
        if device_id:
            cred = SnmpCredential.objects.filter(device_id=device_id, is_active=True).first()
            if not cred:
                return Response({'error': 'not_found', 'message': 'No SNMP credential for device.'}, status=404)
            log = poll_snmp_device(cred)
            return Response(SnmpPollLogSerializer(log).data)
        return Response(poll_all_snmp_devices())
