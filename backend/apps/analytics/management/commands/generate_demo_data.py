from django.core.management.base import BaseCommand

from apps.analytics.anomaly import detect_anomalies, generate_demo_metrics
from apps.analytics.predictions import compute_availability_daily, generate_predictions
from apps.analytics.services import aggregate_hourly_metrics


class Command(BaseCommand):
    help = 'Generate demo metrics for presentation and testing'

    def add_arguments(self, parser):
        parser.add_argument('--hours', type=int, default=24)
        parser.add_argument('--no-spike', action='store_true')

    def handle(self, *args, **options):
        result = generate_demo_metrics(hours=options['hours'], inject_spike=not options['no_spike'])
        aggregate_hourly_metrics(hours_back=options['hours'])
        anomalies = detect_anomalies(hours_back=options['hours'] + 1)
        predictions = generate_predictions()
        self.stdout.write(self.style.SUCCESS(
            f"Demo data: {result['metrics_created']} metrics on {result['devices']} devices, "
            f"{anomalies} anomalies, {predictions} predictions"
        ))
