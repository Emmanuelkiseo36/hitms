from django.test import TestCase
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from apps.accounts.models import Permission, Role, RolePermission, User
from apps.devices.models import Device, DeviceType
from apps.discovery.models import AuthorizedNetworkRange, DiscoveryScan


class HITMSPhase4Tests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.role = Role.objects.create(name='IT Admin', code='it_admin_p4')
        for code in ['devices.view', 'devices.create', 'reports.view', 'reports.generate']:
            perm, _ = Permission.objects.get_or_create(code=code, defaults={'name': code})
            RolePermission.objects.create(role=self.role, permission=perm)

        self.user = User.objects.create_user(username='p4admin', password='TestPass123!', role=self.role)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {Token.objects.create(user=self.user).key}')

        self.device_type = DeviceType.objects.create(name='PC', code='PCP4B', asset_prefix='HITMS-PC-')
        self.device = Device.objects.create(
            asset_id='HITMS-PC-0100', name='Report PC', device_type=self.device_type, created_by=self.user
        )

    def test_report_summary(self):
        response = self.client.get('/api/v1/reports/summary/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_devices', response.data)
        self.assertGreaterEqual(response.data['total_devices'], 1)

    def test_report_export_csv(self):
        response = self.client.get('/api/v1/reports/export/?type=devices&export_format=csv')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('text/csv', response['Content-Type'])
        self.assertIn(b'HITMS-PC-0100', response.content)

    def test_analytics_dashboard(self):
        perm, _ = Permission.objects.get_or_create(code='reports.view', defaults={'name': 'reports.view'})
        response = self.client.get('/api/v1/analytics/dashboard/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('device_status', response.data)

    def test_qr_code_download(self):
        response = self.client.get(f'/api/v1/devices/{self.device.id}/qr-code/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response['Content-Type'], 'image/png')

    def test_qr_scan_lookup(self):
        response = self.client.get(f'/api/v1/devices/scan/{self.device.qr_identifier}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['asset_id'], 'HITMS-PC-0100')

    def test_network_range_create(self):
        response = self.client.post('/api/v1/discovery/ranges/', {
            'name': 'Lab Network', 'cidr': '192.168.10.0/24', 'description': 'Lab VLAN',
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_discovery_scan_localhost(self):
        response = self.client.post('/api/v1/discovery/scans/start/', {'cidr': '127.0.0.1/32'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'COMPLETED')
