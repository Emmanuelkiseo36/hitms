from django.urls import path

from .views import (
    AnalyticsCycleView,
    AnalyticsDashboardView,
    AnomalyAcknowledgeView,
    AnomalyListView,
    DeviceAnalyticsView,
    PredictionListView,
)

urlpatterns = [
    path('analytics/dashboard/', AnalyticsDashboardView.as_view(), name='analytics-dashboard'),
    path('analytics/devices/<int:device_id>/', DeviceAnalyticsView.as_view(), name='device-analytics'),
    path('analytics/anomalies/', AnomalyListView.as_view(), name='anomaly-list'),
    path('analytics/anomalies/<int:anomaly_id>/acknowledge/', AnomalyAcknowledgeView.as_view(), name='anomaly-ack'),
    path('analytics/predictions/', PredictionListView.as_view(), name='prediction-list'),
    path('analytics/cycle/', AnalyticsCycleView.as_view(), name='analytics-cycle'),
]
