import uuid

from django.db import models


class MetricAggregate(models.Model):
    """Hourly aggregated device metrics for analytics."""

    device = models.ForeignKey('devices.Device', on_delete=models.CASCADE, related_name='metric_aggregates')
    period_start = models.DateTimeField(db_index=True)
    period_end = models.DateTimeField()

    cpu_avg = models.FloatField(default=0)
    cpu_max = models.FloatField(default=0)
    ram_avg = models.FloatField(default=0)
    ram_max = models.FloatField(default=0)
    disk_avg = models.FloatField(default=0)
    sample_count = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-period_start']
        unique_together = ['device', 'period_start']
        indexes = [
            models.Index(fields=['device', '-period_start']),
        ]


class DeviceAvailabilityDaily(models.Model):
    device = models.ForeignKey('devices.Device', on_delete=models.CASCADE, related_name='availability_daily')
    date = models.DateField(db_index=True)
    online_minutes = models.PositiveIntegerField(default=0)
    offline_minutes = models.PositiveIntegerField(default=0)
    availability_percent = models.FloatField(default=0)

    class Meta:
        unique_together = ['device', 'date']
        ordering = ['-date']


class MetricAnomaly(models.Model):
    class MetricType(models.TextChoices):
        CPU = 'CPU', 'CPU Usage'
        RAM = 'RAM', 'RAM Usage'
        DISK = 'DISK', 'Disk Usage'

    class Severity(models.TextChoices):
        LOW = 'LOW', 'Low'
        MEDIUM = 'MEDIUM', 'Medium'
        HIGH = 'HIGH', 'High'

    class Status(models.TextChoices):
        OPEN = 'OPEN', 'Open'
        ACKNOWLEDGED = 'ACKNOWLEDGED', 'Acknowledged'
        RESOLVED = 'RESOLVED', 'Resolved'

    device = models.ForeignKey('devices.Device', on_delete=models.CASCADE, related_name='anomalies')
    metric_type = models.CharField(max_length=10, choices=MetricType.choices)
    detected_at = models.DateTimeField(db_index=True)
    observed_value = models.FloatField()
    expected_value = models.FloatField()
    deviation_score = models.FloatField(help_text='Z-score or deviation multiplier')
    severity = models.CharField(max_length=10, choices=Severity.choices, default=Severity.MEDIUM)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-detected_at']
        indexes = [
            models.Index(fields=['device', '-detected_at']),
            models.Index(fields=['status']),
        ]


class MaintenancePrediction(models.Model):
    device = models.ForeignKey('devices.Device', on_delete=models.CASCADE, related_name='predictions')
    predicted_issue = models.CharField(max_length=100)
    confidence = models.FloatField(help_text='0.0 to 1.0')
    predicted_date = models.DateField()
    basis = models.TextField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['predicted_date']
