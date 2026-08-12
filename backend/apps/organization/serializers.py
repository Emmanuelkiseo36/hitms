from rest_framework import serializers

from .models import Building, Department, Floor, Room


class DepartmentSerializer(serializers.ModelSerializer):
    head_user_name = serializers.CharField(source='head_user.get_full_name', read_only=True)

    class Meta:
        model = Department
        fields = [
            'id', 'name', 'code', 'description', 'head_user', 'head_user_name',
            'is_active', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class BuildingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Building
        fields = ['id', 'name', 'code', 'address', 'description', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class FloorSerializer(serializers.ModelSerializer):
    building_name = serializers.CharField(source='building.name', read_only=True)

    class Meta:
        model = Floor
        fields = [
            'id', 'building', 'building_name', 'name', 'level_number',
            'description', 'is_active', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class RoomSerializer(serializers.ModelSerializer):
    floor_name = serializers.CharField(source='floor.name', read_only=True)
    building_name = serializers.CharField(source='floor.building.name', read_only=True)

    class Meta:
        model = Room
        fields = [
            'id', 'floor', 'floor_name', 'building_name', 'name', 'room_number',
            'description', 'is_active', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
