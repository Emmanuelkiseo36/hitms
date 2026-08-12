from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import MaintenanceScheduleViewSet, MaintenanceTicketViewSet, urlpatterns as extra_urls

router = DefaultRouter()
router.register(r'tickets', MaintenanceTicketViewSet, basename='ticket')
router.register(r'maintenance/schedules', MaintenanceScheduleViewSet, basename='maintenance-schedule')

urlpatterns = extra_urls + [
    path('', include(router.urls)),
]
