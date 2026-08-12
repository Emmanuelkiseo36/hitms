from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AlertRuleViewSet, AlertSummaryView, AlertViewSet, NotificationViewSet

router = DefaultRouter()
router.register(r'alert-rules', AlertRuleViewSet, basename='alert-rule')
router.register(r'alerts', AlertViewSet, basename='alert')
router.register(r'notifications', NotificationViewSet, basename='notification')

urlpatterns = [
    path('alerts/summary/', AlertSummaryView.as_view(), name='alert-summary'),
    path('', include(router.urls)),
]
