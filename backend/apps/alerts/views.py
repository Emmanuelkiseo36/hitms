from django.urls import include, path
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.permissions import permission_required

from .models import Alert, AlertRule, Notification
from .serializers import (
    AlertDetailSerializer,
    AlertListSerializer,
    AlertRuleSerializer,
    NotificationSerializer,
    ResolveAlertSerializer,
)
from .services import acknowledge_alert, resolve_alert


class AlertRuleViewSet(viewsets.ModelViewSet):
    queryset = AlertRule.objects.all()
    serializer_class = AlertRuleSerializer
    permission_classes = [permission_required('alerts.manage')]


class AlertViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Alert.objects.select_related('device', 'rule', 'acknowledged_by', 'resolved_by').all()
    filterset_fields = ['status', 'severity', 'device']
    search_fields = ['title', 'message', 'alert_id', 'device__asset_id', 'device__name']
    ordering_fields = ['triggered_at', 'severity']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return AlertDetailSerializer
        return AlertListSerializer

    def get_permissions(self):
        return [permission_required('alerts.view')()]

    @action(detail=True, methods=['post'])
    def acknowledge(self, request, pk=None):
        alert = self.get_object()
        acknowledge_alert(alert, request.user)
        return Response(AlertDetailSerializer(alert).data)

    @action(detail=True, methods=['post'])
    def resolve(self, request, pk=None):
        alert = self.get_object()
        serializer = ResolveAlertSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        resolve_alert(alert, request.user, serializer.validated_data.get('resolution_notes', ''))
        return Response(AlertDetailSerializer(alert).data)


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = NotificationSerializer

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).order_by('-created_at')

    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        notification = self.get_object()
        notification.is_read = True
        notification.save(update_fields=['is_read'])
        return Response(NotificationSerializer(notification).data)

    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        return Response({'message': 'All notifications marked as read.'})


    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        count = Notification.objects.filter(user=request.user, is_read=False).count()
        return Response({'unread_count': count})


class AlertSummaryView(APIView):
    permission_classes = [permission_required('alerts.view')]

    def get(self, request):
        from django.db.models import Count
        qs = Alert.objects.filter(status__in=[
            Alert.Status.TRIGGERED, Alert.Status.ACKNOWLEDGED, Alert.Status.INVESTIGATING
        ])
        by_severity = dict(qs.values_list('severity').annotate(c=Count('id')).values_list('severity', 'c'))
        return Response({
            'active_count': qs.count(),
            'critical': by_severity.get('CRITICAL', 0),
            'high': by_severity.get('HIGH', 0),
            'medium': by_severity.get('MEDIUM', 0),
            'low': by_severity.get('LOW', 0),
        })
