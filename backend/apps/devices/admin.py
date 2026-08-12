from django.contrib import admin

from .models import AssetIdSequence, Device, DeviceStatusHistory, DeviceType, Supplier


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ['asset_id', 'name', 'device_type', 'status', 'department', 'monitoring_enabled']
    list_filter = ['status', 'device_type', 'department', 'monitoring_enabled']
    search_fields = ['asset_id', 'name', 'hostname', 'serial_number']


admin.site.register(DeviceType)
admin.site.register(Supplier)
admin.site.register(AssetIdSequence)
admin.site.register(DeviceStatusHistory)
