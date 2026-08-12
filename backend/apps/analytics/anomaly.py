import math
import random
from datetime import timedelta

from django.conf import settings
from django.utils import timezone

from apps.customization.models import FeatureFlag
from apps.devices.models import Device
from apps.monitoring.models import DeviceMetric

from .models import MetricAnomaly


ZSCORE_THRESHOLD = 2.5


def _zscore(value: float, mean: float, std: float) -> float:
    if std <= 0:
        return 0.0
    return abs((value - mean) / std)


def _severity_for_zscore(z: float) -> str:
    if z >= 4:
        return MetricAnomaly.Severity.HIGH
    if z >= 3:
        return MetricAnomaly.Severity.MEDIUM
    return MetricAnomaly.Severity.LOW


def detect_anomalies(hours_back: int = 168) -> int:
    """Statistical anomaly detection using z-scores on recent metrics."""
    since = timezone.now() - timedelta(hours=hours_back)
    created = 0
    devices = Device.objects.filter(monitoring_enabled=True, deleted_at__isnull=True)

    for device in devices:
        metrics = list(
            DeviceMetric.objects.filter(device=device, recorded_at__gte=since)
            .order_by('recorded_at')
            .values('id', 'recorded_at', 'cpu_usage', 'ram_percent', 'disk_percent')
        )
        if len(metrics) < 10:
            continue

        for field, metric_type in [
            ('cpu_usage', MetricAnomaly.MetricType.CPU),
            ('ram_percent', MetricAnomaly.MetricType.RAM),
            ('disk_percent', MetricAnomaly.MetricType.DISK),
        ]:
            values = [m[field] for m in metrics]
            mean = sum(values) / len(values)
            variance = sum((v - mean) ** 2 for v in values) / len(values)
            std = math.sqrt(variance)

            for sample in metrics[-5:]:
                observed = sample[field]
                z = _zscore(observed, mean, std)
                if z < ZSCORE_THRESHOLD:
                    continue

                exists = MetricAnomaly.objects.filter(
                    device=device,
                    metric_type=metric_type,
                    detected_at=sample['recorded_at'],
                ).exists()
                if exists:
                    continue

                MetricAnomaly.objects.create(
                    device=device,
                    metric_type=metric_type,
                    detected_at=sample['recorded_at'],
                    observed_value=round(observed, 2),
                    expected_value=round(mean, 2),
                    deviation_score=round(z, 2),
                    severity=_severity_for_zscore(z),
                    message=(
                        f'{metric_type} spike detected: {observed:.1f}% '
                        f'(baseline {mean:.1f}%, z-score {z:.1f})'
                    ),
                )
                created += 1

    return created


def is_demo_mode_active() -> bool:
    if not settings.DEMO_MODE_ENABLED:
        return False
    return FeatureFlag.objects.filter(code='demo_mode', is_enabled=True).exists()


def generate_demo_metrics(hours: int = 24, inject_spike: bool = False) -> dict:
    """Generate simulated metrics for demo devices."""
    now = timezone.now()
    devices = Device.objects.filter(is_demo=True, deleted_at__isnull=True)
    if not devices.exists():
        devices = Device.objects.filter(monitoring_enabled=True, deleted_at__isnull=True)[:3]
        devices.update(is_demo=True)
        devices = Device.objects.filter(is_demo=True, deleted_at__isnull=True)

    created = 0
    for device in devices:
        device.monitoring_enabled = True
        device.status = Device.Status.ONLINE
        device.last_seen_at = now
        device.save(update_fields=['monitoring_enabled', 'status', 'last_seen_at'])

        for hour in range(hours):
            recorded_at = now - timedelta(hours=hours - hour)
            cpu = random.uniform(15, 55)
            ram = random.uniform(30, 70)
            disk = random.uniform(40, 75)

            if inject_spike and hour == hours - 1:
                cpu = random.uniform(92, 98)

            DeviceMetric.objects.create(
                device=device,
                recorded_at=recorded_at,
                cpu_usage=round(cpu, 1),
                cpu_avg=round(cpu, 1),
                cpu_max=round(cpu + 5, 1),
                ram_total_mb=16384,
                ram_used_mb=round(16384 * ram / 100),
                ram_percent=round(ram, 1),
                disk_total_gb=512,
                disk_used_gb=round(512 * disk / 100, 1),
                disk_free_gb=round(512 * (100 - disk) / 100, 1),
                disk_percent=round(disk, 1),
                uptime_seconds=86400 * 7,
                raw_data={'source': 'demo_simulation'},
            )
            created += 1

    return {'devices': devices.count(), 'metrics_created': created}
