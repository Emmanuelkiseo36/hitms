from django.contrib.auth import get_user_model
from django.urls import include, path
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import log_audit
from apps.core.permissions import permission_required

from .models import MaintenanceSchedule, MaintenanceTicket
from .serializers import (
    AssignTicketSerializer,
    MaintenanceScheduleSerializer,
    MaintenanceTicketCreateSerializer,
    MaintenanceTicketDetailSerializer,
    MaintenanceTicketListSerializer,
    UpdateStatusSerializer,
)
from .services import assign_ticket, update_ticket_status

User = get_user_model()


class MaintenanceTicketViewSet(viewsets.ModelViewSet):
    queryset = MaintenanceTicket.objects.select_related(
        'device', 'reporter', 'department', 'assigned_technician'
    ).all()
    filterset_fields = ['status', 'priority', 'category', 'assigned_technician', 'device']
    search_fields = ['ticket_id', 'title', 'description', 'device__asset_id']
    ordering_fields = ['created_at', 'priority', 'status']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return MaintenanceTicketDetailSerializer
        if self.action == 'create':
            return MaintenanceTicketCreateSerializer
        return MaintenanceTicketListSerializer

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [permission_required('maintenance.view')()]
        if self.action == 'create':
            return [permission_required('maintenance.create')()]
        return [permission_required('maintenance.manage')()]

    def perform_create(self, serializer):
        ticket = serializer.save()
        log_audit(
            user=self.request.user,
            action='TICKET_CREATE',
            resource='maintenance_ticket',
            resource_id=ticket.ticket_id,
            ip_address=self.request.META.get('REMOTE_ADDR'),
        )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(
            MaintenanceTicketListSerializer(serializer.instance).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=['post'])
    def assign(self, request, pk=None):
        ticket = self.get_object()
        serializer = AssignTicketSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        technician = User.objects.get(id=serializer.validated_data['assigned_technician'])
        assign_ticket(ticket, technician, request.user)
        return Response(MaintenanceTicketDetailSerializer(ticket).data)

    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        ticket = self.get_object()
        serializer = UpdateStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        update_ticket_status(
            ticket,
            serializer.validated_data['status'],
            request.user,
            serializer.validated_data.get('resolution_notes', ''),
        )
        return Response(MaintenanceTicketDetailSerializer(ticket).data)


class MaintenanceScheduleViewSet(viewsets.ModelViewSet):
    queryset = MaintenanceSchedule.objects.select_related('device', 'assigned_technician').all()
    serializer_class = MaintenanceScheduleSerializer
    filterset_fields = ['device', 'is_active', 'frequency']
    permission_classes = [permission_required('maintenance.manage')]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class MaintenanceSummaryView(APIView):
    permission_classes = [permission_required('maintenance.view')]

    def get(self, request):
        from django.db.models import Count
        from django.utils import timezone
        qs = MaintenanceTicket.objects.exclude(status__in=[
            MaintenanceTicket.Status.CLOSED, MaintenanceTicket.Status.CANCELLED, MaintenanceTicket.Status.RESOLVED
        ])
        by_status = dict(qs.values_list('status').annotate(c=Count('id')).values_list('status', 'c'))
        overdue = MaintenanceSchedule.objects.filter(
            is_active=True, next_due_date__lt=timezone.now().date()
        ).count()
        return Response({
            'open_count': qs.count(),
            'by_status': by_status,
            'overdue_schedules': overdue,
        })


urlpatterns = [
    path('maintenance/summary/', MaintenanceSummaryView.as_view(), name='maintenance-summary'),
]
