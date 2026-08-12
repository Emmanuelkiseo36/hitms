from rest_framework import authentication, exceptions

from .models import MonitoringAgent


class AgentAuthentication(authentication.BaseAuthentication):
    """Authenticate monitoring agents via X-Agent-Key header."""

    keyword = 'Agent'

    def authenticate(self, request):
        agent_key = request.META.get('HTTP_X_AGENT_KEY')
        agent_uuid = request.META.get('HTTP_X_AGENT_UUID')

        if not agent_key or not agent_uuid:
            return None

        try:
            agent = MonitoringAgent.objects.select_related('device').get(agent_uuid=agent_uuid)
        except MonitoringAgent.DoesNotExist:
            raise exceptions.AuthenticationFailed('Invalid agent credentials.')

        if agent.status == MonitoringAgent.Status.REVOKED:
            raise exceptions.AuthenticationFailed('Agent has been revoked.')

        if not agent.verify_key(agent_key):
            raise exceptions.AuthenticationFailed('Invalid agent credentials.')

        return (agent, None)
