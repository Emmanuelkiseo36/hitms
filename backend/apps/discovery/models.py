import ipaddress
import platform
import subprocess
import socket
from concurrent.futures import ThreadPoolExecutor, as_completed

from django.db import models
from django.utils import timezone


class AuthorizedNetworkRange(models.Model):
    name = models.CharField(max_length=200)
    cidr = models.CharField(max_length=50, help_text='e.g., 192.168.1.0/24')
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, related_name='network_ranges'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.cidr})'


class DiscoveryScan(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        RUNNING = 'RUNNING', 'Running'
        COMPLETED = 'COMPLETED', 'Completed'
        FAILED = 'FAILED', 'Failed'
        CANCELLED = 'CANCELLED', 'Cancelled'

    network_range = models.ForeignKey(
        AuthorizedNetworkRange, on_delete=models.CASCADE, related_name='scans', null=True, blank=True
    )
    cidr = models.CharField(max_length=50)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    initiated_by = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, related_name='discovery_scans'
    )
    devices_found = models.PositiveIntegerField(default=0)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']


class DiscoveredDevice(models.Model):
    class ReviewStatus(models.TextChoices):
        DISCOVERED = 'DISCOVERED', 'Discovered'
        REGISTERED = 'REGISTERED', 'Registered'
        IGNORED = 'IGNORED', 'Ignored'

    scan = models.ForeignKey(DiscoveryScan, on_delete=models.CASCADE, related_name='discovered_devices')
    ip_address = models.GenericIPAddressField(protocol='IPv4')
    hostname = models.CharField(max_length=255, blank=True)
    mac_address = models.CharField(max_length=17, blank=True)
    device_type_guess = models.CharField(max_length=50, blank=True)
    is_reachable = models.BooleanField(default=False)
    detected_protocol = models.CharField(max_length=20, default='ICMP')
    review_status = models.CharField(max_length=20, choices=ReviewStatus.choices, default=ReviewStatus.DISCOVERED)
    registered_device = models.ForeignKey(
        'devices.Device', on_delete=models.SET_NULL, null=True, blank=True, related_name='discovery_records'
    )
    discovered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['ip_address']
        unique_together = ['scan', 'ip_address']


def ping_host(ip: str, timeout: int = 1) -> bool:
    """ICMP reachability check using system ping."""
    param = '-n' if platform.system().lower() == 'windows' else '-c'
    timeout_param = '-w' if platform.system().lower() == 'windows' else '-W'
    timeout_val = str(timeout * 1000 if platform.system().lower() == 'windows' else timeout)
    try:
        result = subprocess.run(
            ['ping', param, '1', timeout_param, timeout_val, ip],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=timeout + 2,
        )
        return result.returncode == 0
    except Exception:
        return False


def resolve_hostname(ip: str) -> str:
    try:
        return socket.gethostbyaddr(ip)[0]
    except Exception:
        return ''


def run_discovery_scan(scan: DiscoveryScan, max_hosts: int = 254) -> DiscoveryScan:
    scan.status = DiscoveryScan.Status.RUNNING
    scan.started_at = timezone.now()
    scan.save()

    try:
        network = ipaddress.ip_network(scan.cidr, strict=False)
        hosts = list(network.hosts())[:max_hosts]
        found = 0

        with ThreadPoolExecutor(max_workers=20) as executor:
            futures = {executor.submit(ping_host, str(h)): str(h) for h in hosts}
            for future in as_completed(futures):
                ip = futures[future]
                if future.result():
                    hostname = resolve_hostname(ip)
                    DiscoveredDevice.objects.update_or_create(
                        scan=scan,
                        ip_address=ip,
                        defaults={
                            'hostname': hostname,
                            'is_reachable': True,
                            'detected_protocol': 'ICMP',
                            'device_type_guess': 'Unknown',
                        },
                    )
                    found += 1

        scan.devices_found = found
        scan.status = DiscoveryScan.Status.COMPLETED
        scan.completed_at = timezone.now()
        scan.save()
    except Exception as e:
        scan.status = DiscoveryScan.Status.FAILED
        scan.error_message = str(e)
        scan.completed_at = timezone.now()
        scan.save()

    return scan
