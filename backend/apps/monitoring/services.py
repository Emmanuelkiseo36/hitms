from django.utils import timezone

from apps.devices.models import Device, DeviceStatusHistory

from .models import AgentHeartbeat, DeviceMetric, MonitoringAgent, MonitoringConfig


def update_device_status(device: Device, new_status: str, reason: str = '', user=None):
    if device.status == new_status:
        return
    if device.status == Device.Status.RETIRED:
        return
    old = device.status
    device.status = new_status
    device.save(update_fields=['status', 'updated_at'])
    DeviceStatusHistory.objects.create(
        device=device,
        previous_status=old,
        new_status=new_status,
        reason=reason,
        changed_by=user,
    )


def process_heartbeat(agent: MonitoringAgent, ip_address=None, agent_version='') -> dict:
    now = timezone.now()
    agent.last_heartbeat_at = now
    agent.save(update_fields=['last_heartbeat_at', 'updated_at'])

    device = agent.device
    if device and agent.status == MonitoringAgent.Status.ACTIVE:
        device.last_seen_at = now
        if device.status in (Device.Status.UNKNOWN, Device.Status.OFFLINE, Device.Status.WARNING):
            update_device_status(device, Device.Status.ONLINE, reason='Agent heartbeat received')
        elif device.status == Device.Status.ONLINE:
            device.save(update_fields=['last_seen_at', 'updated_at'])
        else:
            device.save(update_fields=['last_seen_at'])

    AgentHeartbeat.objects.create(
        agent=agent,
        device=device,
        ip_address=ip_address,
        agent_version=agent_version or agent.agent_version,
    )

    return {
        'status': agent.status,
        'device_id': device.id if device else None,
        'monitoring_enabled': device.monitoring_enabled if device else False,
    }


def process_metrics(agent: MonitoringAgent, metrics_data: dict) -> DeviceMetric | None:
    if not agent.is_active or not agent.device:
        return None

    device = agent.device
    if not device.monitoring_enabled or device.status == Device.Status.RETIRED:
        return None

    now = timezone.now()
    device.last_seen_at = now
    if device.status != Device.Status.ONLINE:
        update_device_status(device, Device.Status.ONLINE, reason='Metrics received')

    from apps.core.broadcast import broadcast_dashboard_update
    broadcast_dashboard_update({
        'event': 'metrics_received',
        'device_id': device.id,
        'asset_id': device.asset_id,
        'status': device.status,
    })

    metric = DeviceMetric.objects.create(
        device=device,
        recorded_at=metrics_data.get('recorded_at') or now,
        cpu_usage=metrics_data.get('cpu_usage', 0),
        cpu_avg=metrics_data.get('cpu_avg'),
        cpu_max=metrics_data.get('cpu_max'),
        ram_total_mb=metrics_data.get('ram_total_mb', 0),
        ram_used_mb=metrics_data.get('ram_used_mb', 0),
        ram_percent=metrics_data.get('ram_percent', 0),
        disk_total_gb=metrics_data.get('disk_total_gb', 0),
        disk_used_gb=metrics_data.get('disk_used_gb', 0),
        disk_free_gb=metrics_data.get('disk_free_gb'),
        disk_percent=metrics_data.get('disk_percent', 0),
        network_upload_bytes=metrics_data.get('network_upload_bytes', 0),
        network_download_bytes=metrics_data.get('network_download_bytes', 0),
        network_total_bytes=metrics_data.get('network_total_bytes', 0),
        uptime_seconds=metrics_data.get('uptime_seconds', 0),
        raw_data=metrics_data.get('raw_data', {}),
    )

    from apps.alerts.services import evaluate_metric_alerts
    evaluate_metric_alerts(device, metric)

    return metric


def check_offline_devices():
    """Mark devices offline/warning based on missed heartbeats."""
    config = MonitoringConfig.get()
    warning_intervals = config.heartbeat_warning_intervals
    offline_intervals = config.heartbeat_offline_intervals

    now = timezone.now()
    agents = MonitoringAgent.objects.filter(
        status=MonitoringAgent.Status.ACTIVE,
        device__isnull=False,
        device__monitoring_enabled=True,
        device__deleted_at__isnull=True,
    ).exclude(device__status=Device.Status.RETIRED).select_related('device')

    results = {'warning': 0, 'offline': 0, 'online': 0}

    for agent in agents:
        device = agent.device
        if not agent.last_heartbeat_at:
            continue

        elapsed = (now - agent.last_heartbeat_at).total_seconds()
        interval = max(device.monitoring_interval, 30)
        missed = elapsed / interval

        if missed > offline_intervals:
            if device.status != Device.Status.OFFLINE:
                update_device_status(device, Device.Status.OFFLINE, reason='Missed heartbeats')
                from apps.alerts.services import create_offline_alert
                create_offline_alert(device)
                results['offline'] += 1
        elif missed > warning_intervals:
            if device.status == Device.Status.ONLINE:
                update_device_status(device, Device.Status.WARNING, reason='Delayed heartbeat')
                results['warning'] += 1
        else:
            results['online'] += 1

    return results


def approve_agent(agent: MonitoringAgent, user, device_data: dict | None = None) -> Device:
    from apps.devices.models import DeviceType
    from apps.devices.services import generate_asset_id

    if agent.status != MonitoringAgent.Status.PENDING:
        raise ValueError('Agent is not pending approval.')

    if agent.device_id:
        device = agent.device
    elif device_data:
        device_type_id = device_data.get('device_type')
        device_type = DeviceType.objects.get(id=device_type_id)
        asset_id = device_data.get('asset_id') or generate_asset_id(device_type.id)
        device = Device.objects.create(
            asset_id=asset_id,
            name=device_data.get('name') or agent.hostname,
            device_type=device_type,
            hostname=agent.hostname,
            ip_address=agent.ip_address or device_data.get('ip_address'),
            mac_address=agent.mac_address or device_data.get('mac_address', ''),
            manufacturer=device_data.get('manufacturer', ''),
            model=device_data.get('model', ''),
            monitoring_protocol=Device.MonitoringProtocol.AGENT,
            monitoring_enabled=True,
            monitoring_interval=device_data.get('monitoring_interval', 60),
            registration_source=Device.RegistrationSource.AGENT,
            status=Device.Status.ONLINE,
            lifecycle_status=Device.AssetLifecycle.ACTIVE,
            department_id=device_data.get('department'),
            building_id=device_data.get('building'),
            floor_id=device_data.get('floor'),
            room_id=device_data.get('room'),
            created_by=user,
        )
        if agent.ram_total_mb:
            device.description = f'RAM: {agent.ram_total_mb} MB, CPU: {agent.cpu_info}'
            device.save(update_fields=['description'])
    else:
        raise ValueError('device_data required when agent has no linked device.')

    agent.device = device
    agent.status = MonitoringAgent.Status.ACTIVE
    agent.approved_by = user
    agent.approved_at = timezone.now()
    agent.save()

    device.last_seen_at = timezone.now()
    device.save(update_fields=['last_seen_at'])

    return device


def reject_agent(agent: MonitoringAgent, user, reason: str = ''):
    agent.status = MonitoringAgent.Status.REJECTED
    agent.rejected_reason = reason
    agent.approved_by = user
    agent.approved_at = timezone.now()
    agent.save()
