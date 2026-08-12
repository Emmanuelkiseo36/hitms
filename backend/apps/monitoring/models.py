import hashlib
import secrets
import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone


def hash_agent_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


def generate_agent_key() -> str:
    return secrets.token_urlsafe(32)


class MonitoringConfig(models.Model):
    """Global monitoring thresholds (admin-configurable)."""

    heartbeat_warning_intervals = models.PositiveIntegerField(default=2)
    heartbeat_offline_intervals = models.PositiveIntegerField(default=5)
    metrics_retention_days = models.PositiveIntegerField(default=30)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Monitoring Configuration'

    @classmethod
    def get(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class EnrollmentToken(models.Model):
    token = models.CharField(max_length=64, unique=True, db_index=True)
    label = models.CharField(max_length=200, blank=True)
    created_by = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, related_name='enrollment_tokens'
    )
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)
    is_revoked = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    @classmethod
    def create_token(cls, user, label='', hours=None):
        hours = hours or settings.AGENT_ENROLLMENT_TOKEN_EXPIRY_HOURS
        raw = secrets.token_urlsafe(24)
        return cls.objects.create(
            token=raw,
            label=label,
            created_by=user,
            expires_at=timezone.now() + timezone.timedelta(hours=hours),
        ), raw

    def is_valid(self) -> bool:
        if self.is_revoked or self.used_at:
            return False
        return timezone.now() < self.expires_at

    def mark_used(self):
        self.used_at = timezone.now()
        self.save(update_fields=['used_at'])


class MonitoringAgent(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending Registration'
        ACTIVE = 'ACTIVE', 'Active'
        REVOKED = 'REVOKED', 'Revoked'
        REJECTED = 'REJECTED', 'Rejected'

    agent_uuid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    agent_key_hash = models.CharField(max_length=64)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    device = models.OneToOneField(
        'devices.Device', on_delete=models.SET_NULL, null=True, blank=True, related_name='monitoring_agent'
    )
    enrollment_token = models.ForeignKey(
        EnrollmentToken, on_delete=models.SET_NULL, null=True, blank=True, related_name='agents'
    )

    # Reported at registration
    hostname = models.CharField(max_length=255)
    os_name = models.CharField(max_length=100, blank=True)
    os_version = models.CharField(max_length=100, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True, protocol='IPv4')
    mac_address = models.CharField(max_length=17, blank=True)
    agent_version = models.CharField(max_length=50, default='1.0.0')
    cpu_info = models.CharField(max_length=500, blank=True)
    ram_total_mb = models.PositiveIntegerField(null=True, blank=True)
    storage_total_gb = models.FloatField(null=True, blank=True)

    last_heartbeat_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_agents'
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    rejected_reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['hostname']),
        ]

    def __str__(self):
        return f'Agent {self.hostname} ({self.status})'

    def set_agent_key(self, raw_key: str):
        self.agent_key_hash = hash_agent_key(raw_key)

    def verify_key(self, raw_key: str) -> bool:
        return self.agent_key_hash == hash_agent_key(raw_key)

    @property
    def is_active(self) -> bool:
        return self.status == self.Status.ACTIVE and self.device_id is not None

    @property
    def is_authenticated(self) -> bool:
        return True

    @property
    def is_anonymous(self) -> bool:
        return False


class AgentHeartbeat(models.Model):
    agent = models.ForeignKey(MonitoringAgent, on_delete=models.CASCADE, related_name='heartbeats')
    device = models.ForeignKey(
        'devices.Device', on_delete=models.CASCADE, related_name='heartbeats', null=True, blank=True
    )
    received_at = models.DateTimeField(auto_now_add=True, db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True, protocol='IPv4')
    agent_version = models.CharField(max_length=50, blank=True)

    class Meta:
        ordering = ['-received_at']
        indexes = [
            models.Index(fields=['agent', '-received_at']),
        ]


class DeviceMetric(models.Model):
    device = models.ForeignKey('devices.Device', on_delete=models.CASCADE, related_name='metrics')
    recorded_at = models.DateTimeField(db_index=True)

    cpu_usage = models.FloatField(help_text='Current CPU %')
    cpu_avg = models.FloatField(null=True, blank=True)
    cpu_max = models.FloatField(null=True, blank=True)

    ram_total_mb = models.FloatField()
    ram_used_mb = models.FloatField()
    ram_percent = models.FloatField()

    disk_total_gb = models.FloatField()
    disk_used_gb = models.FloatField()
    disk_free_gb = models.FloatField(null=True, blank=True)
    disk_percent = models.FloatField()

    network_upload_bytes = models.BigIntegerField(default=0)
    network_download_bytes = models.BigIntegerField(default=0)
    network_total_bytes = models.BigIntegerField(default=0)

    uptime_seconds = models.BigIntegerField(default=0)
    raw_data = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ['-recorded_at']
        indexes = [
            models.Index(fields=['device', '-recorded_at']),
        ]


class SnmpCredential(models.Model):
    class Version(models.TextChoices):
        V2C = 'v2c', 'SNMP v2c'

    device = models.OneToOneField(
        'devices.Device', on_delete=models.CASCADE, related_name='snmp_credential'
    )
    name = models.CharField(max_length=200)
    version = models.CharField(max_length=10, choices=Version.choices, default=Version.V2C)
    community_encrypted = models.TextField(help_text='Fernet-encrypted community string')
    port = models.PositiveIntegerField(default=161)
    is_active = models.BooleanField(default=True)
    last_poll_at = models.DateTimeField(null=True, blank=True)
    last_poll_status = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']


class SnmpPollLog(models.Model):
    device = models.ForeignKey('devices.Device', on_delete=models.CASCADE, related_name='snmp_polls')
    polled_at = models.DateTimeField(auto_now_add=True)
    success = models.BooleanField(default=False)
    sys_name = models.CharField(max_length=255, blank=True)
    sys_uptime = models.BigIntegerField(null=True, blank=True)
    error_message = models.TextField(blank=True)

    class Meta:
        ordering = ['-polled_at']
