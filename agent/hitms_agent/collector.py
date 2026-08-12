import json
import os
import platform
import socket
import uuid
from pathlib import Path

import psutil

AGENT_VERSION = '1.0.0'
CONFIG_DIR = Path(os.environ.get('HITMS_AGENT_CONFIG_DIR', Path.home() / '.hitms-agent'))
CONFIG_FILE = CONFIG_DIR / 'config.json'


def get_config() -> dict:
    if CONFIG_FILE.exists():
        return json.loads(CONFIG_FILE.read_text())
    return {}


def save_config(config: dict):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(config, indent=2))


def collect_system_info() -> dict:
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    if platform.system() == 'Windows':
        disk = psutil.disk_usage('C:\\')

    mac = ''
    try:
        mac = ':'.join(f'{(uuid.getnode() >> ele) & 0xff:02x}' for ele in range(40, -1, -8))
    except Exception:
        pass

    hostname = socket.gethostname()
    ip = ''
    try:
        ip = socket.gethostbyname(hostname)
    except Exception:
        pass

    return {
        'hostname': hostname,
        'os_name': platform.system(),
        'os_version': platform.version(),
        'ip_address': ip,
        'mac_address': mac,
        'agent_version': AGENT_VERSION,
        'cpu_info': platform.processor() or platform.machine(),
        'ram_total_mb': int(mem.total / (1024 * 1024)),
        'storage_total_gb': round(disk.total / (1024 ** 3), 2),
    }


def collect_metrics() -> dict:
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    if platform.system() == 'Windows':
        disk = psutil.disk_usage('C:\\')

    net = psutil.net_io_counters()
    cpu = psutil.cpu_percent(interval=1)

    return {
        'cpu_usage': cpu,
        'cpu_avg': cpu,
        'cpu_max': cpu,
        'ram_total_mb': round(mem.total / (1024 * 1024), 2),
        'ram_used_mb': round(mem.used / (1024 * 1024), 2),
        'ram_percent': mem.percent,
        'disk_total_gb': round(disk.total / (1024 ** 3), 2),
        'disk_used_gb': round(disk.used / (1024 ** 3), 2),
        'disk_free_gb': round(disk.free / (1024 ** 3), 2),
        'disk_percent': disk.percent,
        'network_upload_bytes': net.bytes_sent,
        'network_download_bytes': net.bytes_recv,
        'network_total_bytes': net.bytes_sent + net.bytes_recv,
        'uptime_seconds': int(__import__('time').time() - psutil.boot_time()),
    }
