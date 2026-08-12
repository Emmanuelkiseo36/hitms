import re
import uuid

from django.core.exceptions import ValidationError
from django.core.validators import validate_ipv4_address
from django.db import models, transaction


def validate_mac_address(value):
    if not value:
        return
    pattern = r'^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$'
    if not re.match(pattern, value):
        raise ValidationError('Enter a valid MAC address (e.g., AA:BB:CC:DD:EE:FF).')


class DeviceType(models.Model):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=10, unique=True)
    description = models.TextField(blank=True)
    asset_prefix = models.CharField(max_length=20, help_text='e.g., HITMS-PC-')
    is_system = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class AssetIdSequence(models.Model):
    device_type = models.OneToOneField(DeviceType, on_delete=models.CASCADE, related_name='sequence')
    last_number = models.PositiveIntegerField(default=0)

    @classmethod
    def generate_asset_id(cls, device_type: DeviceType) -> str:
        with transaction.atomic():
            seq, _ = cls.objects.select_for_update().get_or_create(
                device_type=device_type,
                defaults={'last_number': 0},
            )
            seq.last_number += 1
            seq.save(update_fields=['last_number'])
            return f'{device_type.asset_prefix}{seq.last_number:04d}'


class Supplier(models.Model):
    name = models.CharField(max_length=200, unique=True)
    contact_name = models.CharField(max_length=200, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    address = models.TextField(blank=True)
    website = models.URLField(blank=True)
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Device(models.Model):
    class Status(models.TextChoices):
        UNKNOWN = 'UNKNOWN', 'Unknown'
        ONLINE = 'ONLINE', 'Online'
        WARNING = 'WARNING', 'Warning'
        OFFLINE = 'OFFLINE', 'Offline'
        MAINTENANCE = 'MAINTENANCE', 'Maintenance'
        RETIRED = 'RETIRED', 'Retired'

    class Criticality(models.TextChoices):
        LOW = 'LOW', 'Low'
        MEDIUM = 'MEDIUM', 'Medium'
        HIGH = 'HIGH', 'High'
        CRITICAL = 'CRITICAL', 'Critical'

    class Condition(models.TextChoices):
        NEW = 'NEW', 'New'
        GOOD = 'GOOD', 'Good'
        FAIR = 'FAIR', 'Fair'
        POOR = 'POOR', 'Poor'
        DAMAGED = 'DAMAGED', 'Damaged'

    class MonitoringProtocol(models.TextChoices):
        AGENT = 'AGENT', 'HITMS Agent'
        SNMP = 'SNMP', 'SNMP'
        MANUAL = 'MANUAL', 'Manual'
        NONE = 'NONE', 'None'

    class RegistrationSource(models.TextChoices):
        MANUAL = 'MANUAL', 'Manual'
        AGENT = 'AGENT', 'Agent'
        DISCOVERY = 'DISCOVERY', 'Discovery'

    class AssetLifecycle(models.TextChoices):
        REGISTERED = 'REGISTERED', 'Registered'
        IN_STOCK = 'IN_STOCK', 'In Stock'
        ASSIGNED = 'ASSIGNED', 'Assigned'
        UNDER_MAINTENANCE = 'UNDER_MAINTENANCE', 'Under Maintenance'
        ACTIVE = 'ACTIVE', 'Active'
        RETIRED = 'RETIRED', 'Retired'
        DISPOSED = 'DISPOSED', 'Disposed'

    # Basic information
    asset_id = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    device_type = models.ForeignKey(DeviceType, on_delete=models.PROTECT, related_name='devices')
    manufacturer = models.CharField(max_length=200, blank=True)
    model = models.CharField(max_length=200, blank=True)
    serial_number = models.CharField(max_length=200, blank=True, db_index=True)
    description = models.TextField(blank=True)

    # Network information
    ip_address = models.GenericIPAddressField(null=True, blank=True, protocol='IPv4')
    mac_address = models.CharField(max_length=17, blank=True, validators=[validate_mac_address])
    hostname = models.CharField(max_length=255, blank=True, db_index=True)
    network_segment = models.CharField(max_length=100, blank=True)
    monitoring_protocol = models.CharField(
        max_length=20, choices=MonitoringProtocol.choices, default=MonitoringProtocol.NONE
    )

    # Organizational information
    department = models.ForeignKey(
        'organization.Department', on_delete=models.SET_NULL, null=True, blank=True, related_name='devices'
    )
    building = models.ForeignKey(
        'organization.Building', on_delete=models.SET_NULL, null=True, blank=True, related_name='devices'
    )
    floor = models.ForeignKey(
        'organization.Floor', on_delete=models.SET_NULL, null=True, blank=True, related_name='devices'
    )
    room = models.ForeignKey(
        'organization.Room', on_delete=models.SET_NULL, null=True, blank=True, related_name='devices'
    )
    assigned_user = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_devices'
    )

    # Financial information
    purchase_date = models.DateField(null=True, blank=True)
    purchase_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True, related_name='devices')
    warranty_start = models.DateField(null=True, blank=True)
    warranty_expiry = models.DateField(null=True, blank=True)

    # Operational information
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.UNKNOWN)
    condition = models.CharField(max_length=20, choices=Condition.choices, default=Condition.GOOD)
    criticality = models.CharField(max_length=20, choices=Criticality.choices, default=Criticality.MEDIUM)
    lifecycle_status = models.CharField(
        max_length=30, choices=AssetLifecycle.choices, default=AssetLifecycle.REGISTERED
    )
    monitoring_enabled = models.BooleanField(default=False)
    monitoring_interval = models.PositiveIntegerField(default=60, help_text='Seconds between heartbeats')

    # Metadata
    registration_source = models.CharField(
        max_length=20, choices=RegistrationSource.choices, default=RegistrationSource.MANUAL
    )
    is_demo = models.BooleanField(default=False)
    qr_identifier = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    last_seen_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, related_name='created_devices'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'monitoring_enabled']),
            models.Index(fields=['department', 'status']),
            models.Index(fields=['asset_id']),
        ]

    def __str__(self):
        return f'{self.asset_id} - {self.name}'

    @property
    def is_deleted(self):
        return self.deleted_at is not None


class DeviceStatusHistory(models.Model):
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='status_history')
    previous_status = models.CharField(max_length=20)
    new_status = models.CharField(max_length=20)
    reason = models.TextField(blank=True)
    changed_by = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, blank=True
    )
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-changed_at']
