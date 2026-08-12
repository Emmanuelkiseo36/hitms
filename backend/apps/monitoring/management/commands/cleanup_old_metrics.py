from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.monitoring.models import AgentHeartbeat, DeviceMetric


class Command(BaseCommand):
    help = 'Delete monitoring data older than retention settings'

    def add_arguments(self, parser):
        parser.add_argument('--days', type=int, default=30, help='Raw metrics retention in days')

    def handle(self, *args, **options):
        cutoff = timezone.now() - timedelta(days=options['days'])
        metrics_deleted, _ = DeviceMetric.objects.filter(recorded_at__lt=cutoff).delete()
        heartbeats_deleted, _ = AgentHeartbeat.objects.filter(received_at__lt=cutoff).delete()
        self.stdout.write(self.style.SUCCESS(
            f'Retention cleanup: {metrics_deleted} metrics, {heartbeats_deleted} heartbeats removed'
        ))
