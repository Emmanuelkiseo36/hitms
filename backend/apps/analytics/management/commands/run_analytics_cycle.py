from django.core.management.base import BaseCommand

from apps.analytics.anomaly import detect_anomalies
from apps.analytics.predictions import compute_availability_daily, generate_predictions
from apps.analytics.services import aggregate_hourly_metrics


class Command(BaseCommand):
    help = 'Run analytics aggregation, anomaly detection, and predictions'

    def handle(self, *args, **options):
        aggregate_hourly_metrics(hours_back=48)
        anomalies = detect_anomalies()
        predictions = generate_predictions()
        availability = compute_availability_daily(days_back=7)
        self.stdout.write(self.style.SUCCESS(
            f'Cycle complete: {anomalies} anomalies, {predictions} predictions, '
            f'{availability} availability records'
        ))
