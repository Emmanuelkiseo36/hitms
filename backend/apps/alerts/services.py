from django.utils import timezone

from apps.accounts.models import User
from apps.devices.models import Device

from .models import Alert, AlertRule, Notification

_alert_counter = 0


def _next_alert_id() -> str:
    global _alert_counter
    last = Alert.objects.order_by('-id').first()
    num = (last.id + 1) if last else 1
    return f'ALT-{num:06d}'


def _notify_it_staff(alert: Alert):
    users = User.objects.filter(
        is_active_account=True,
        role__role_permissions__permission__code='alerts.view',
    ).distinct()[:20]
    for user in users:
        Notification.objects.create(
            user=user,
            notification_type=Notification.NotificationType.ALERT,
            title=alert.title,
            message=alert.message,
            alert=alert,
        )


def create_alert(
    device: Device,
    title: str,
    message: str,
    severity: str,
    rule: AlertRule | None = None,
    metric_value: float | None = None,
) -> Alert:
    open_alert = Alert.objects.filter(
        device=device,
        title=title,
        status__in=[Alert.Status.TRIGGERED, Alert.Status.ACKNOWLEDGED, Alert.Status.INVESTIGATING],
    ).first()
    if open_alert:
        return open_alert

    alert = Alert.objects.create(
        alert_id=_next_alert_id(),
        device=device,
        rule=rule,
        title=title,
        message=message,
        severity=severity,
        metric_value=metric_value,
    )
    _notify_it_staff(alert)
    return alert


def create_offline_alert(device: Device) -> Alert:
    rule = AlertRule.objects.filter(
        rule_type=AlertRule.RuleType.DEVICE_OFFLINE, is_enabled=True
    ).first()
    severity = rule.severity if rule else AlertRule.Severity.HIGH
    return create_alert(
        device=device,
        title=f'Device Offline: {device.name}',
        message=f'{device.asset_id} ({device.hostname or device.name}) has not sent a heartbeat.',
        severity=severity,
        rule=rule,
    )


def evaluate_metric_alerts(device: Device, metric):
    if device.status == Device.Status.RETIRED:
        return

    rules = AlertRule.objects.filter(is_enabled=True).exclude(
        rule_type=AlertRule.RuleType.DEVICE_OFFLINE
    )

    for rule in rules:
        value = None
        if rule.rule_type == AlertRule.RuleType.CPU_HIGH:
            value = metric.cpu_usage
        elif rule.rule_type == AlertRule.RuleType.RAM_HIGH:
            value = metric.ram_percent
        elif rule.rule_type == AlertRule.RuleType.DISK_HIGH:
            value = metric.disk_percent

        if value is not None and value >= rule.threshold:
            create_alert(
                device=device,
                title=f'{rule.name}: {device.name}',
                message=f'{device.asset_id} — {rule.get_rule_type_display()} at {value:.1f}% (threshold {rule.threshold}%)',
                severity=rule.severity,
                rule=rule,
                metric_value=value,
            )


def acknowledge_alert(alert: Alert, user):
    alert.status = Alert.Status.ACKNOWLEDGED
    alert.acknowledged_at = timezone.now()
    alert.acknowledged_by = user
    alert.save()


def resolve_alert(alert: Alert, user, notes: str = ''):
    alert.status = Alert.Status.RESOLVED
    alert.resolved_at = timezone.now()
    alert.resolved_by = user
    alert.resolution_notes = notes
    alert.save()

    if alert.device and alert.device.status == Device.Status.OFFLINE:
        pass  # status updated separately when agent returns
