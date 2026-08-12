from django.db import models
from django.utils import timezone


class MaintenanceTicket(models.Model):
    class Status(models.TextChoices):
        OPEN = 'OPEN', 'Open'
        ASSIGNED = 'ASSIGNED', 'Assigned'
        IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
        WAITING = 'WAITING', 'Waiting'
        RESOLVED = 'RESOLVED', 'Resolved'
        CLOSED = 'CLOSED', 'Closed'
        CANCELLED = 'CANCELLED', 'Cancelled'

    class Priority(models.TextChoices):
        LOW = 'LOW', 'Low'
        MEDIUM = 'MEDIUM', 'Medium'
        HIGH = 'HIGH', 'High'
        CRITICAL = 'CRITICAL', 'Critical'

    class Category(models.TextChoices):
        HARDWARE = 'HARDWARE', 'Hardware failure'
        SOFTWARE = 'SOFTWARE', 'Software problem'
        NETWORK = 'NETWORK', 'Network problem'
        PRINTER = 'PRINTER', 'Printer problem'
        SERVER = 'SERVER', 'Server problem'
        SECURITY = 'SECURITY', 'Security issue'
        PERFORMANCE = 'PERFORMANCE', 'Performance issue'
        PREVENTIVE = 'PREVENTIVE', 'Preventive maintenance'
        OTHER = 'OTHER', 'Other'

    ticket_id = models.CharField(max_length=20, unique=True, db_index=True)
    device = models.ForeignKey(
        'devices.Device', on_delete=models.SET_NULL, null=True, blank=True, related_name='tickets'
    )
    reporter = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, related_name='reported_tickets'
    )
    department = models.ForeignKey(
        'organization.Department', on_delete=models.SET_NULL, null=True, blank=True, related_name='tickets'
    )
    title = models.CharField(max_length=300)
    description = models.TextField()
    priority = models.CharField(max_length=20, choices=Priority.choices, default=Priority.MEDIUM)
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.OTHER)
    assigned_technician = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_tickets'
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    related_alert = models.ForeignKey(
        'alerts.Alert', on_delete=models.SET_NULL, null=True, blank=True, related_name='tickets'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    assigned_at = models.DateTimeField(null=True, blank=True)
    first_response_at = models.DateTimeField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    resolution_notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', '-created_at']),
            models.Index(fields=['assigned_technician', 'status']),
        ]

    def __str__(self):
        return f'{self.ticket_id} - {self.title}'


class MaintenanceHistory(models.Model):
    ticket = models.ForeignKey(MaintenanceTicket, on_delete=models.CASCADE, related_name='history')
    user = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=100)
    previous_status = models.CharField(max_length=20, blank=True)
    new_status = models.CharField(max_length=20, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']


class MaintenanceSchedule(models.Model):
    class Frequency(models.TextChoices):
        WEEKLY = 'WEEKLY', 'Weekly'
        MONTHLY = 'MONTHLY', 'Monthly'
        QUARTERLY = 'QUARTERLY', 'Quarterly'
        YEARLY = 'YEARLY', 'Yearly'

    device = models.ForeignKey('devices.Device', on_delete=models.CASCADE, related_name='maintenance_schedules')
    title = models.CharField(max_length=300)
    description = models.TextField(blank=True)
    frequency = models.CharField(max_length=20, choices=Frequency.choices, default=Frequency.MONTHLY)
    next_due_date = models.DateField()
    assigned_technician = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='maintenance_schedules'
    )
    is_active = models.BooleanField(default=True)
    last_completed_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, related_name='created_schedules'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['next_due_date']

    @property
    def is_overdue(self) -> bool:
        return self.is_active and self.next_due_date < timezone.now().date()
