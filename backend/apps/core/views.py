import os
from django.conf import settings
from django.db import connection
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.alerts.models import Alert
from apps.core.permissions import permission_required
from apps.devices.models import Device
from apps.maintenance.models import MaintenanceTicket
from apps.monitoring.models import MonitoringAgent, SnmpCredential


def _redis_ok() -> bool:
    if os.environ.get('USE_INMEMORY_CHANNELS', '').lower() == 'true':
        return True
    try:
        import redis
        url = settings.CELERY_BROKER_URL
        if not url.startswith('redis://'):
            return False
        client = redis.from_url(url, socket_connect_timeout=2)
        return client.ping()
    except Exception:
        return False


class HealthCheckView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        db_ok = False
        try:
            connection.ensure_connection()
            db_ok = True
        except Exception:
            pass

        redis_ok = _redis_ok()
        inmemory = os.environ.get('USE_INMEMORY_CHANNELS', '').lower() == 'true'
        healthy = db_ok and (redis_ok or inmemory)

        return Response({
            'status': 'healthy' if healthy else 'degraded',
            'backend': 'ok',
            'database': 'ok' if db_ok else 'error',
            'redis': 'ok' if redis_ok else 'error',
            'version': '1.0.0',
        })


class SystemStatusView(APIView):
    permission_classes = [permission_required('settings.manage')]

    def get(self, request):
        devices = Device.objects.filter(deleted_at__isnull=True)
        return Response({
            'health': {
                'database': 'ok',
                'redis': 'ok' if _redis_ok() else 'error',
            },
            'counts': {
                'devices': devices.count(),
                'online': devices.filter(status=Device.Status.ONLINE).count(),
                'offline': devices.filter(status=Device.Status.OFFLINE).count(),
                'active_agents': MonitoringAgent.objects.filter(status=MonitoringAgent.Status.ACTIVE).count(),
                'pending_agents': MonitoringAgent.objects.filter(status=MonitoringAgent.Status.PENDING).count(),
                'open_alerts': Alert.objects.exclude(
                    status__in=[Alert.Status.RESOLVED, Alert.Status.CLOSED]
                ).count(),
                'open_tickets': MaintenanceTicket.objects.exclude(
                    status__in=[
                        MaintenanceTicket.Status.RESOLVED,
                        MaintenanceTicket.Status.CLOSED,
                        MaintenanceTicket.Status.CANCELLED,
                    ]
                ).count(),
                'snmp_devices': SnmpCredential.objects.filter(is_active=True).count(),
            },
            'features': {
                'mode': 'live',
            },
            'scheduled_tasks': list(settings.CELERY_BEAT_SCHEDULE.keys()),
        })
