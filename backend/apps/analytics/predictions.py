from datetime import datetime, timedelta

from django.utils import timezone

from apps.devices.models import Device
from apps.monitoring.models import AgentHeartbeat, DeviceMetric

from .models import MaintenancePrediction, MetricAggregate


def compute_availability_daily(days_back: int = 7) -> int:
    """Compute daily availability from heartbeats and metric samples."""
    updated = 0
    today = timezone.now().date()
    devices = Device.objects.filter(monitoring_enabled=True, deleted_at__isnull=True)

    for offset in range(days_back):
        day = today - timedelta(days=offset)
        day_start = timezone.make_aware(datetime.combine(day, datetime.min.time()))
        day_end = day_start + timedelta(days=1)

        for device in devices:
            metric_count = DeviceMetric.objects.filter(
                device=device, recorded_at__gte=day_start, recorded_at__lt=day_end
            ).count()
            heartbeat_count = AgentHeartbeat.objects.filter(
                device=device, received_at__gte=day_start, received_at__lt=day_end
            ).count()

            samples = metric_count + heartbeat_count
            online_minutes = min(samples * 5, 1440)
            offline_minutes = max(1440 - online_minutes, 0)
            availability = round((online_minutes / 1440) * 100, 1) if online_minutes else 0

            from .models import DeviceAvailabilityDaily
            DeviceAvailabilityDaily.objects.update_or_create(
                device=device,
                date=day,
                defaults={
                    'online_minutes': online_minutes,
                    'offline_minutes': offline_minutes,
                    'availability_percent': availability,
                },
            )
            updated += 1

    return updated


def generate_predictions() -> int:
    """Simple trend-based maintenance predictions from hourly aggregates."""
    created = 0
    since = timezone.now() - timedelta(days=14)
    devices = Device.objects.filter(monitoring_enabled=True, deleted_at__isnull=True)

    for device in devices:
        aggregates = list(
            MetricAggregate.objects.filter(device=device, period_start__gte=since)
            .order_by('period_start')
            .values_list('disk_avg', flat=True)
        )
        if len(aggregates) < 5:
            continue

        recent = aggregates[-5:]
        trend = recent[-1] - recent[0]
        if trend <= 2:
            MaintenancePrediction.objects.filter(device=device, is_active=True).update(is_active=False)
            continue

        days_to_full = max(1, int((95 - recent[-1]) / max(trend / 5, 0.5)))
        predicted_date = (timezone.now() + timedelta(days=days_to_full)).date()
        confidence = min(0.95, 0.5 + trend / 20)

        MaintenancePrediction.objects.filter(device=device, predicted_issue='disk_capacity').update(is_active=False)
        MaintenancePrediction.objects.create(
            device=device,
            predicted_issue='disk_capacity',
            confidence=round(confidence, 2),
            predicted_date=predicted_date,
            basis=f'Disk usage rose {trend:.1f}% over recent hourly aggregates.',
        )
        created += 1

    return created
