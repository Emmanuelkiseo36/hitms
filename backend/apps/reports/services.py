import io

import qrcode
from django.http import HttpResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from openpyxl import Workbook

from django.db.models import Count

from apps.alerts.models import Alert
from apps.devices.models import Device
from apps.maintenance.models import MaintenanceTicket


def generate_devices_csv() -> str:
    lines = ['Asset ID,Name,Type,Department,Status,IP Address,Monitoring']
    for d in Device.objects.filter(deleted_at__isnull=True).select_related('device_type', 'department'):
        lines.append(','.join([
            d.asset_id,
            f'"{d.name}"',
            d.device_type.name,
            d.department.name if d.department else '',
            d.status,
            d.ip_address or '',
            'Yes' if d.monitoring_enabled else 'No',
        ]))
    return '\n'.join(lines)


def generate_devices_excel() -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = 'Devices'
    ws.append(['Asset ID', 'Name', 'Type', 'Department', 'Status', 'IP', 'Monitoring'])
    for d in Device.objects.filter(deleted_at__isnull=True).select_related('device_type', 'department'):
        ws.append([
            d.asset_id, d.name, d.device_type.name,
            d.department.name if d.department else '',
            d.status, d.ip_address or '',
            'Yes' if d.monitoring_enabled else 'No',
        ])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def generate_devices_pdf() -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = [
        Paragraph('HITMS Device Report', styles['Title']),
        Spacer(1, 12),
    ]
    data = [['Asset ID', 'Name', 'Type', 'Status', 'Department']]
    for d in Device.objects.filter(deleted_at__isnull=True).select_related('device_type', 'department')[:100]:
        data.append([
            d.asset_id, d.name[:30], d.device_type.name,
            d.status, (d.department.name if d.department else '')[:20],
        ])
    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e40af')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
    ]))
    elements.append(table)
    doc.build(elements)
    return buf.getvalue()


def generate_alerts_csv() -> str:
    lines = ['Alert ID,Title,Severity,Status,Device,Triggered At']
    for a in Alert.objects.select_related('device').all()[:500]:
        lines.append(','.join([
            a.alert_id, f'"{a.title}"', a.severity, a.status,
            a.device.asset_id if a.device else '', str(a.triggered_at),
        ]))
    return '\n'.join(lines)


def generate_maintenance_csv() -> str:
    lines = ['Ticket ID,Title,Status,Priority,Device,Created At']
    for t in MaintenanceTicket.objects.select_related('device').all()[:500]:
        lines.append(','.join([
            t.ticket_id, f'"{t.title}"', t.status, t.priority,
            t.device.asset_id if t.device else '', str(t.created_at),
        ]))
    return '\n'.join(lines)


def get_report_summary() -> dict:
    devices = Device.objects.filter(deleted_at__isnull=True)
    return {
        'total_devices': devices.count(),
        'online': devices.filter(status=Device.Status.ONLINE).count(),
        'offline': devices.filter(status=Device.Status.OFFLINE).count(),
        'open_alerts': Alert.objects.filter(status__in=[
            Alert.Status.TRIGGERED, Alert.Status.ACKNOWLEDGED, Alert.Status.INVESTIGATING
        ]).count(),
        'open_tickets': MaintenanceTicket.objects.exclude(status__in=[
            MaintenanceTicket.Status.CLOSED, MaintenanceTicket.Status.CANCELLED, MaintenanceTicket.Status.RESOLVED
        ]).count(),
        'by_type': list(
            devices.values('device_type__name').annotate(count=Count('id')).values('device_type__name', 'count')
        ),
    }
