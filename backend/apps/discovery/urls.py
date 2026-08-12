from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import DiscoveredDeviceViewSet, DiscoveryScanViewSet, NetworkRangeViewSet

router = DefaultRouter()
router.register(r'discovery/ranges', NetworkRangeViewSet, basename='network-range')
router.register(r'discovery/scans', DiscoveryScanViewSet, basename='discovery-scan')
router.register(r'discovery/devices', DiscoveredDeviceViewSet, basename='discovered-device')

urlpatterns = [
    path('', include(router.urls)),
]
