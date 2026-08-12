from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import DeviceQRScanView, DeviceTypeViewSet, DeviceViewSet, SupplierViewSet

router = DefaultRouter()
router.register(r'devices', DeviceViewSet, basename='device')
router.register(r'device-types', DeviceTypeViewSet, basename='device-type')
router.register(r'suppliers', SupplierViewSet, basename='supplier')

urlpatterns = [
    path('devices/scan/<uuid:qr_identifier>/', DeviceQRScanView.as_view(), name='device-qr-scan'),
    path('', include(router.urls)),
]
