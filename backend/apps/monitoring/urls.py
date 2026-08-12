from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AgentHeartbeatView,
    AgentMetricsView,
    AgentRegisterView,
    AgentStatusView,
    DeviceMetricsView,
    EnrollmentTokenViewSet,
    MonitoringAgentViewSet,
    MonitoringConfigView,
    SnmpCredentialViewSet,
    SnmpPollView,
)

router = DefaultRouter()
router.register(r'enrollment-tokens', EnrollmentTokenViewSet, basename='enrollment-token')
router.register(r'agents/manage', MonitoringAgentViewSet, basename='monitoring-agent')
router.register(r'snmp/credentials', SnmpCredentialViewSet, basename='snmp-credential')

agent_urlpatterns = [
    path('agents/register/', AgentRegisterView.as_view(), name='agent-register'),
    path('agents/status/', AgentStatusView.as_view(), name='agent-status'),
    path('agents/heartbeat/', AgentHeartbeatView.as_view(), name='agent-heartbeat'),
    path('agents/metrics/', AgentMetricsView.as_view(), name='agent-metrics'),
]

urlpatterns = [
    path('monitoring/config/', MonitoringConfigView.as_view(), name='monitoring-config'),
    path('monitoring/snmp/poll/', SnmpPollView.as_view(), name='snmp-poll'),
    path('devices/<int:device_id>/metrics/', DeviceMetricsView.as_view(), name='device-metrics'),
    path('', include(router.urls)),
] + agent_urlpatterns
