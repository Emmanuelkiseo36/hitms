from rest_framework import serializers

from .models import MaintenanceHistory, MaintenanceSchedule, MaintenanceTicket


class MaintenanceTicketListSerializer(serializers.ModelSerializer):
    device_name = serializers.CharField(source='device.name', read_only=True)
    device_asset_id = serializers.CharField(source='device.asset_id', read_only=True)
    reporter_name = serializers.CharField(source='reporter.get_full_name', read_only=True)
    technician_name = serializers.CharField(source='assigned_technician.get_full_name', read_only=True)
    department_name = serializers.CharField(source='department.name', read_only=True)

    class Meta:
        model = MaintenanceTicket
        fields = [
            'id', 'ticket_id', 'title', 'device', 'device_name', 'device_asset_id',
            'reporter', 'reporter_name', 'department', 'department_name',
            'priority', 'category', 'status', 'assigned_technician', 'technician_name',
            'created_at', 'resolved_at',
        ]


class MaintenanceTicketDetailSerializer(serializers.ModelSerializer):
    device_name = serializers.CharField(source='device.name', read_only=True)
    device_asset_id = serializers.CharField(source='device.asset_id', read_only=True)
    reporter_name = serializers.CharField(source='reporter.get_full_name', read_only=True)
    technician_name = serializers.CharField(source='assigned_technician.get_full_name', read_only=True)
    department_name = serializers.CharField(source='department.name', read_only=True)
    history = serializers.SerializerMethodField()

    class Meta:
        model = MaintenanceTicket
        fields = [
            'id', 'ticket_id', 'title', 'description', 'device', 'device_name', 'device_asset_id',
            'reporter', 'reporter_name', 'department', 'department_name',
            'priority', 'category', 'status', 'assigned_technician', 'technician_name',
            'related_alert', 'created_at', 'updated_at', 'assigned_at',
            'first_response_at', 'resolved_at', 'closed_at', 'resolution_notes', 'history',
        ]

    def get_history(self, obj):
        return MaintenanceHistorySerializer(obj.history.all()[:20], many=True).data


class MaintenanceHistorySerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)

    class Meta:
        model = MaintenanceHistory
        fields = ['id', 'user', 'user_name', 'action', 'previous_status', 'new_status', 'notes', 'created_at']


class MaintenanceTicketCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = MaintenanceTicket
        fields = [
            'device', 'department', 'title', 'description',
            'priority', 'category', 'related_alert',
        ]

    def create(self, validated_data):
        from .services import generate_ticket_id, log_history
        validated_data['ticket_id'] = generate_ticket_id()
        validated_data['reporter'] = self.context['request'].user
        ticket = super().create(validated_data)
        log_history(ticket, self.context['request'].user, 'CREATED', '', ticket.status, 'Ticket created')
        return ticket


class AssignTicketSerializer(serializers.Serializer):
    assigned_technician = serializers.IntegerField()


class UpdateStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=MaintenanceTicket.Status.choices)
    resolution_notes = serializers.CharField(required=False, allow_blank=True)


class MaintenanceScheduleSerializer(serializers.ModelSerializer):
    device_name = serializers.CharField(source='device.name', read_only=True)
    device_asset_id = serializers.CharField(source='device.asset_id', read_only=True)
    technician_name = serializers.CharField(source='assigned_technician.get_full_name', read_only=True)
    is_overdue = serializers.BooleanField(read_only=True)

    class Meta:
        model = MaintenanceSchedule
        fields = [
            'id', 'device', 'device_name', 'device_asset_id', 'title', 'description',
            'frequency', 'next_due_date', 'assigned_technician', 'technician_name',
            'is_active', 'is_overdue', 'last_completed_at', 'created_at',
        ]
        read_only_fields = ['id', 'created_at', 'last_completed_at']
