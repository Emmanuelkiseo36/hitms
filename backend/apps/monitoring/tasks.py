from celery import shared_task

from .services import check_offline_devices
from .snmp_service import poll_all_snmp_devices


@shared_task(name='monitoring.check_offline_devices')
def check_offline_devices_task():
    return check_offline_devices()


@shared_task(name='monitoring.poll_snmp_devices')
def poll_snmp_devices_task():
    return poll_all_snmp_devices()