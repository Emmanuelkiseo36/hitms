from rest_framework import serializers, viewsets

from apps.core.permissions import permission_required

from .models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    user_display = serializers.CharField(source='user.get_full_name', read_only=True)

    class Meta:
        model = AuditLog
        fields = [
            'id', 'user', 'user_display', 'username', 'action', 'resource',
            'resource_id', 'ip_address', 'before_value', 'after_value',
            'details', 'timestamp',
        ]
        read_only_fields = fields


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.select_related('user').all()
    serializer_class = AuditLogSerializer
    permission_classes = [permission_required('audit.view')]
    filterset_fields = ['action', 'resource', 'user']
    search_fields = ['username', 'action', 'resource', 'resource_id', 'details']
    ordering_fields = ['timestamp']
