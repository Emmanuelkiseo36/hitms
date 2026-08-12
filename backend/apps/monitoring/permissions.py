from rest_framework import permissions

from .models import MonitoringAgent


class IsActiveAgent(permissions.BasePermission):
    message = 'Agent is not active or not linked to a device.'

    def has_permission(self, request, view):
        agent = request.user
        if not isinstance(agent, MonitoringAgent):
            return False
        return agent.status == MonitoringAgent.Status.ACTIVE and agent.device_id is not None


class IsPendingOrActiveAgent(permissions.BasePermission):
    def has_permission(self, request, view):
        agent = request.user
        if not isinstance(agent, MonitoringAgent):
            return False
        return agent.status in (MonitoringAgent.Status.PENDING, MonitoringAgent.Status.ACTIVE)
