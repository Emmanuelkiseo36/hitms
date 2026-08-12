from django.utils import timezone

from apps.alerts.models import Notification

from .models import MaintenanceHistory, MaintenanceTicket


def generate_ticket_id() -> str:
    last = MaintenanceTicket.objects.order_by('-id').first()
    num = (last.id + 1) if last else 1
    return f'TKT-{num:06d}'


def log_history(ticket, user, action, previous_status='', new_status='', notes=''):
    MaintenanceHistory.objects.create(
        ticket=ticket,
        user=user,
        action=action,
        previous_status=previous_status,
        new_status=new_status,
        notes=notes,
    )


def notify_user(user, title, message, ticket=None):
    if not user:
        return
    Notification.objects.create(
        user=user,
        notification_type=Notification.NotificationType.MAINTENANCE,
        title=title,
        message=message,
    )


def assign_ticket(ticket: MaintenanceTicket, technician, user):
    old_status = ticket.status
    ticket.assigned_technician = technician
    ticket.status = MaintenanceTicket.Status.ASSIGNED
    ticket.assigned_at = timezone.now()
    ticket.save()
    log_history(ticket, user, 'ASSIGNED', old_status, ticket.status, f'Assigned to {technician.username}')
    notify_user(
        technician,
        f'Ticket assigned: {ticket.ticket_id}',
        ticket.title,
    )


def update_ticket_status(ticket: MaintenanceTicket, new_status: str, user, notes: str = ''):
    old_status = ticket.status
    ticket.status = new_status
    now = timezone.now()

    if new_status == MaintenanceTicket.Status.IN_PROGRESS and not ticket.first_response_at:
        ticket.first_response_at = now
    if new_status == MaintenanceTicket.Status.RESOLVED:
        ticket.resolved_at = now
        ticket.resolution_notes = notes or ticket.resolution_notes
    if new_status == MaintenanceTicket.Status.CLOSED:
        ticket.closed_at = now

    ticket.save()
    log_history(ticket, user, 'STATUS_CHANGE', old_status, new_status, notes)

    if ticket.device and new_status == MaintenanceTicket.Status.IN_PROGRESS:
        from apps.devices.models import Device
        if ticket.device.status != Device.Status.MAINTENANCE:
            from apps.monitoring.services import update_device_status
            update_device_status(ticket.device, Device.Status.MAINTENANCE, reason=f'Ticket {ticket.ticket_id}')

    if ticket.device and new_status in (MaintenanceTicket.Status.RESOLVED, MaintenanceTicket.Status.CLOSED):
        from apps.devices.models import Device
        from apps.monitoring.services import update_device_status
        update_device_status(ticket.device, Device.Status.ONLINE, reason=f'Ticket {ticket.ticket_id} resolved')
