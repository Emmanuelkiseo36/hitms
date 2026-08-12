from celery import shared_task

from .anomaly import detect_anomalies
from .predictions import compute_availability_daily, generate_predictions
from .services import aggregate_hourly_metrics


@shared_task(name='analytics.run_cycle')
def run_analytics_cycle_task():
    aggregate_hourly_metrics(hours_back=48)
    return {
        'anomalies': detect_anomalies(),
        'predictions': generate_predictions(),
        'availability': compute_availability_daily(days_back=1),
    }
