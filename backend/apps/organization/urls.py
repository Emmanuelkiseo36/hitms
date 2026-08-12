from django.urls import include, path
from rest_framework import viewsets
from rest_framework.routers import DefaultRouter

from apps.core.permissions import permission_required

from .models import Building, Department, Floor, Room
from .serializers import BuildingSerializer, DepartmentSerializer, FloorSerializer, RoomSerializer


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    search_fields = ['name', 'code']
    ordering_fields = ['name', 'created_at']
    permission_classes = [permission_required('departments.manage')]


class BuildingViewSet(viewsets.ModelViewSet):
    queryset = Building.objects.all()
    serializer_class = BuildingSerializer
    search_fields = ['name', 'code']
    permission_classes = [permission_required('locations.manage')]


class FloorViewSet(viewsets.ModelViewSet):
    queryset = Floor.objects.select_related('building').all()
    serializer_class = FloorSerializer
    filterset_fields = ['building']
    search_fields = ['name']
    permission_classes = [permission_required('locations.manage')]


class RoomViewSet(viewsets.ModelViewSet):
    queryset = Room.objects.select_related('floor__building').all()
    serializer_class = RoomSerializer
    filterset_fields = ['floor', 'floor__building']
    search_fields = ['name', 'room_number']
    permission_classes = [permission_required('locations.manage')]


router = DefaultRouter()
router.register(r'departments', DepartmentViewSet, basename='department')
router.register(r'buildings', BuildingViewSet, basename='building')
router.register(r'floors', FloorViewSet, basename='floor')
router.register(r'rooms', RoomViewSet, basename='room')

urlpatterns = [
    path('', include(router.urls)),
]
