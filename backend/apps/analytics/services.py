from django.db.models import Avg, Count, Max
from django.utils import timezone

from apps.devices.models import Device
from apps.monitoring.models import DeviceMetric

from .models import DeviceAvailabilityDaily, MetricAggregate


def aggregate_hourly_metrics(hours_back: int = 24):
    """Aggregate raw metrics into hourly buckets."""
    since = timezone.now() - timezone.timedelta(hours=hours_back)
    devices = Device.objects.filter(monitoring_enabled=True, deleted_at__isnull=True)

    for device in devices:
        metrics = DeviceMetric.objects.filter(device=device, recorded_at__gte=since)
        if not metrics.exists():
            continue

        # Group by hour
        hours = {}
        for m in metrics:
            hour_key = m.recorded_at.replace(minute=0, second=0, microsecond=0)
            if hour_key not in hours:
                hours[hour_key] = []
            hours[hour_key].append(m)

        for period_start, samples in hours.items():
            MetricAggregate.objects.update_or_create(
                device=device,
                period_start=period_start,
                defaults={
                    'period_end': period_start + timezone.timedelta(hours=1),
                    'cpu_avg': sum(s.cpu_usage for s in samples) / len(samples),
                    'cpu_max': max(s.cpu_usage for s in samples),
                    'ram_avg': sum(s.ram_percent for s in samples) / len(samples),
                    'ram_max': max(s.ram_percent for s in samples),
                    'disk_avg': sum(s.disk_percent for s in samples) / len(samples),
                    'sample_count': len(samples),
                },
            )


def get_dashboard_analytics():
    devices = Device.objects.filter(deleted_at__isnull=True)
    status_counts = dict(
        devices.values('status').annotate(c=Count('id')).values_list('status', 'c')
    )
    dept_counts = list(
        devices.exclude(department__isnull=True)
        .values('department__name')
        .annotate(count=Count('id'))
        .order_by('-count')[:10]
    )
    type_counts = list(
        devices.values('device_type__name')
        .annotate(count=Count('id'))
        .order_by('-count')
    )

    recent_metrics = DeviceMetric.objects.filter(
        recorded_at__gte=timezone.now() - timezone.timedelta(hours=24)
    ).aggregate(
        avg_cpu=Avg('cpu_usage'),
        max_cpu=Max('cpu_usage'),
        avg_ram=Avg('ram_percent'),
        avg_disk=Avg('disk_percent'),
    )

    return {
        'device_status': status_counts,
        'devices_by_department': dept_counts,
        'devices_by_type': type_counts,
        'metrics_24h': {
            'avg_cpu': round(recent_metrics['avg_cpu'] or 0, 1),
            'max_cpu': round(recent_metrics['max_cpu'] or 0, 1),
            'avg_ram': round(recent_metrics['avg_ram'] or 0, 1),
            'avg_disk': round(recent_metrics['avg_disk'] or 0, 1),
        },
        'total_devices': devices.count(),
        'monitoring_enabled': devices.filter(monitoring_enabled=True).count(),
    }


def get_device_analytics(device_id: int, days: int = 7):
    since = timezone.now() - timezone.timedelta(days=days)
    aggregates = MetricAggregate.objects.filter(
        device_id=device_id, period_start__gte=since
    ).order_by('period_start')
    return list(aggregates.values(
        'period_start', 'cpu_avg', 'cpu_max', 'ram_avg', 'disk_avg', 'sample_count'
    ))
