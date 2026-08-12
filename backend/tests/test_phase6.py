from django.test import TestCase
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from apps.accounts.models import Permission, Role, RolePermission, User
from apps.analytics.anomaly import detect_anomalies, generate_demo_metrics
from apps.customization.models import FeatureFlag
from apps.devices.models import Device, DeviceType
from apps.monitoring.models import DeviceMetric, SnmpCredential
from apps.monitoring.snmp_crypto import encrypt_value


class HITMSPhase6Tests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.role = Role.objects.create(name='Phase6 Admin', code='phase6_admin')
        for code in ['reports.view', 'settings.manage', 'devices.view']:
            perm, _ = Permission.objects.get_or_create(code=code, defaults={'name': code})
            RolePermission.objects.create(role=self.role, permission=perm)

        self.user = User.objects.create_user(username='phase6admin', password='TestPass123!', role=self.role)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {Token.objects.create(user=self.user).key}')

        self.device_type = DeviceType.objects.create(name='PC', code='PCP6', asset_prefix='HITMS-PC-')
        self.device = Device.objects.create(
            asset_id='HITMS-PC-0200',
            name='Analytics PC',
            device_type=self.device_type,
            monitoring_enabled=True,
            is_demo=True,
            ip_address='192.168.1.50',
            created_by=self.user,
        )
        FeatureFlag.objects.get_or_create(code='demo_mode', defaults={'name': 'Demo Mode', 'is_enabled': True})

    def test_generate_demo_metrics(self):
        result = generate_demo_metrics(hours=12, inject_spike=True)
        self.assertGreater(result['metrics_created'], 0)
        self.assertTrue(DeviceMetric.objects.filter(device=self.device).exists())

    def test_anomaly_detection(self):
        generate_demo_metrics(hours=12, inject_spike=True)
        created = detect_anomalies(hours_back=24)
        self.assertGreaterEqual(created, 0)
        response = self.client.get('/api/v1/analytics/anomalies/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_analytics_cycle_endpoint(self):
        generate_demo_metrics(hours=8, inject_spike=False)
        response = self.client.post('/api/v1/analytics/cycle/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('anomalies_detected', response.data)

    def test_predictions_endpoint(self):
        generate_demo_metrics(hours=12, inject_spike=False)
        self.client.post('/api/v1/analytics/cycle/')
        response = self.client.get('/api/v1/analytics/predictions/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_snmp_credential_create(self):
        response = self.client.post('/api/v1/snmp/credentials/', {
            'device': self.device.id,
            'name': 'Test SNMP',
            'community': 'public',
            'port': 161,
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(SnmpCredential.objects.filter(device=self.device).exists())
        self.device.refresh_from_db()
        self.assertEqual(self.device.monitoring_protocol, Device.MonitoringProtocol.SNMP)

    def test_snmp_poll_without_device_ip_fails_gracefully(self):
        SnmpCredential.objects.create(
            device=self.device,
            name='Test',
            community_encrypted=encrypt_value('public'),
        )
        self.device.ip_address = ''
        self.device.save(update_fields=['ip_address'])
        response = self.client.post('/api/v1/monitoring/snmp/poll/', {'device_id': self.device.id}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data['success'])
