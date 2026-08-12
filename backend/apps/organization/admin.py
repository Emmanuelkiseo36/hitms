from django.contrib import admin

from .models import Building, Department, Floor, Room


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'is_active']


@admin.register(Building)
class BuildingAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'is_active']


admin.site.register(Floor)
admin.site.register(Room)
