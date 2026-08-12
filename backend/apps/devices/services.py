from django.db.models import Q

from .models import AssetIdSequence, Device, DeviceType


def check_duplicates(
    asset_id=None,
    serial_number=None,
    hostname=None,
    mac_address=None,
    exclude_id=None,
) -> list[dict]:
    """Check for likely duplicate devices before registration."""
    warnings = []
    qs = Device.objects.filter(deleted_at__isnull=True)
    if exclude_id:
        qs = qs.exclude(id=exclude_id)

    if asset_id:
        if qs.filter(asset_id__iexact=asset_id).exists():
            warnings.append({
                'field': 'asset_id',
                'message': f'A device with asset ID "{asset_id}" already exists.',
                'severity': 'error',
            })

    if serial_number:
        dup = qs.filter(serial_number__iexact=serial_number).first()
        if dup:
            warnings.append({
                'field': 'serial_number',
                'message': f'Serial number matches existing device {dup.asset_id}.',
                'severity': 'warning',
            })

    if hostname:
        dup = qs.filter(hostname__iexact=hostname).first()
        if dup:
            warnings.append({
                'field': 'hostname',
                'message': f'Hostname matches existing device {dup.asset_id}.',
                'severity': 'warning',
            })

    if mac_address:
        dup = qs.filter(mac_address__iexact=mac_address).first()
        if dup:
            warnings.append({
                'field': 'mac_address',
                'message': f'MAC address matches existing device {dup.asset_id}.',
                'severity': 'warning',
            })

    return warnings


def generate_asset_id(device_type_id: int) -> str:
    device_type = DeviceType.objects.get(id=device_type_id)
    return AssetIdSequence.generate_asset_id(device_type)
