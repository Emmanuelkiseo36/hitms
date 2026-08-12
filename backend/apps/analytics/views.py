from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.permissions import permission_required

from .anomaly import detect_anomalies
from .predictions import compute_availability_daily, generate_predictions
from .serializers import MaintenancePredictionSerializer, MetricAnomalySerializer
from .models import MaintenancePrediction, MetricAnomaly
from .services import aggregate_hourly_metrics, get_dashboard_analytics, get_device_analytics


class AnalyticsDashboardView(APIView):
    permission_classes = [permission_required('reports.view')]

    def get(self, request):
        aggregate_hourly_metrics(hours_back=24)
        data = get_dashboard_analytics()
        data['open_anomalies'] = MetricAnomaly.objects.filter(status=MetricAnomaly.Status.OPEN).count()
        data['active_predictions'] = MaintenancePrediction.objects.filter(is_active=True).count()
        return Response(data)


class DeviceAnalyticsView(APIView):
    permission_classes = [permission_required('devices.view')]

    def get(self, request, device_id):
        days = int(request.query_params.get('days', 7))
        return Response(get_device_analytics(device_id, days))


class AnomalyListView(APIView):
    permission_classes = [permission_required('reports.view')]

    def get(self, request):
        status_filter = request.query_params.get('status', 'OPEN')
        qs = MetricAnomaly.objects.select_related('device').order_by('-detected_at')
        if status_filter != 'ALL':
            qs = qs.filter(status=status_filter)
        qs = qs[:100]
        return Response(MetricAnomalySerializer(qs, many=True).data)


class AnomalyAcknowledgeView(APIView):
    permission_classes = [permission_required('reports.view')]

    def post(self, request, anomaly_id):
        anomaly = MetricAnomaly.objects.filter(pk=anomaly_id).first()
        if not anomaly:
            return Response({'error': 'not_found'}, status=404)
        anomaly.status = MetricAnomaly.Status.ACKNOWLEDGED
        anomaly.save(update_fields=['status'])
        return Response(MetricAnomalySerializer(anomaly).data)


class PredictionListView(APIView):
    permission_classes = [permission_required('reports.view')]

    def get(self, request):
        qs = MaintenancePrediction.objects.filter(is_active=True).select_related('device')[:50]
        return Response(MaintenancePredictionSerializer(qs, many=True).data)


class AnalyticsCycleView(APIView):
    permission_classes = [permission_required('settings.manage')]

    def post(self, request):
        aggregate_hourly_metrics(hours_back=48)
        anomalies = detect_anomalies()
        predictions = generate_predictions()
        availability = compute_availability_daily(days_back=7)
        return Response({
            'anomalies_detected': anomalies,
            'predictions_created': predictions,
            'availability_records': availability,
        })
