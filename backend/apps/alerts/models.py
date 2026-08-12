from django.db import models


class AlertRule(models.Model):
    class RuleType(models.TextChoices):
        CPU_HIGH = 'CPU_HIGH', 'CPU Usage High'
        RAM_HIGH = 'RAM_HIGH', 'RAM Usage High'
        DISK_HIGH = 'DISK_HIGH', 'Disk Usage High'
        DEVICE_OFFLINE = 'DEVICE_OFFLINE', 'Device Offline'

    class Severity(models.TextChoices):
        INFO = 'INFO', 'Info'
        LOW = 'LOW', 'Low'
        MEDIUM = 'MEDIUM', 'Medium'
        HIGH = 'HIGH', 'High'
        CRITICAL = 'CRITICAL', 'Critical'

    name = models.CharField(max_length=200)
    rule_type = models.CharField(max_length=30, choices=RuleType.choices)
    threshold = models.FloatField(help_text='Percentage threshold for metric rules')
    severity = models.CharField(max_length=20, choices=Severity.choices, default=Severity.MEDIUM)
    is_enabled = models.BooleanField(default=True)
    applies_to_criticality = models.CharField(max_length=20, blank=True, help_text='Optional filter')
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Alert(models.Model):
    class Status(models.TextChoices):
        TRIGGERED = 'TRIGGERED', 'Triggered'
        ACKNOWLEDGED = 'ACKNOWLEDGED', 'Acknowledged'
        INVESTIGATING = 'INVESTIGATING', 'Investigating'
        RESOLVED = 'RESOLVED', 'Resolved'
        CLOSED = 'CLOSED', 'Closed'

    alert_id = models.CharField(max_length=30, unique=True, db_index=True)
    device = models.ForeignKey(
        'devices.Device', on_delete=models.CASCADE, related_name='alerts', null=True, blank=True
    )
    rule = models.ForeignKey(AlertRule, on_delete=models.SET_NULL, null=True, blank=True, related_name='alerts')
    title = models.CharField(max_length=300)
    message = models.TextField()
    severity = models.CharField(max_length=20, choices=AlertRule.Severity.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.TRIGGERED)

    triggered_at = models.DateTimeField(auto_now_add=True)
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)

    acknowledged_by = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='acknowledged_alerts'
    )
    resolved_by = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='resolved_alerts'
    )
    resolution_notes = models.TextField(blank=True)
    metric_value = models.FloatField(null=True, blank=True)

    class Meta:
        ordering = ['-triggered_at']
        indexes = [
            models.Index(fields=['status', '-triggered_at']),
            models.Index(fields=['device', '-triggered_at']),
            models.Index(fields=['severity']),
        ]


class Notification(models.Model):
    class NotificationType(models.TextChoices):
        ALERT = 'ALERT', 'Alert'
        MAINTENANCE = 'MAINTENANCE', 'Maintenance'
        SYSTEM = 'SYSTEM', 'System'
        AGENT = 'AGENT', 'Agent'

    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=20, choices=NotificationType.choices)
    title = models.CharField(max_length=300)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    alert = models.ForeignKey(Alert, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
