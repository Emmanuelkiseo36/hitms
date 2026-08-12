from django.test import TestCase
from django.utils import timezone
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from apps.accounts.models import Permission, Role, RolePermission, User
from apps.alerts.models import Alert, AlertRule
from apps.devices.models import Device, DeviceType
from apps.monitoring.models import EnrollmentToken, MonitoringAgent, MonitoringConfig, generate_agent_key
from apps.monitoring.services import approve_agent, check_offline_devices, process_heartbeat, process_metrics
from apps.organization.models import Department


class HITMSPhase2Tests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.role = Role.objects.create(name='IT Admin', code='it_admin_p2')
        perms = [
            'devices.view', 'devices.create', 'devices.edit',
            'alerts.view', 'alerts.manage', 'settings.manage',
        ]
        for code in perms:
            perm, _ = Permission.objects.get_or_create(code=code, defaults={'name': code})
            RolePermission.objects.create(role=self.role, permission=perm)

        self.user = User.objects.create_user(username='p2admin', password='TestPass123!', role=self.role)
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')

        self.dept = Department.objects.create(name='IT', code='ITP2')
        self.device_type = DeviceType.objects.create(
            name='Desktop', code='PCP2', asset_prefix='HITMS-PC-', is_system=True
        )
        AlertRule.objects.create(
            name='CPU High', rule_type=AlertRule.RuleType.CPU_HIGH,
            threshold=90, severity=AlertRule.Severity.HIGH, is_enabled=True,
        )
        MonitoringConfig.objects.create(pk=1, heartbeat_warning_intervals=2, heartbeat_offline_intervals=5)

    def _create_enrollment_token(self):
        token_obj, raw = EnrollmentToken.create_token(user=self.user, label='test')
        return raw

    def _register_agent(self, enrollment_token=None):
        token = enrollment_token or self._create_enrollment_token()
        response = self.client.post('/api/v1/agents/register/', {
            'enrollment_token': token,
            'hostname': 'test-pc-01',
            'os_name': 'Windows',
            'os_version': '11',
            'ram_total_mb': 16384,
            'cpu_info': 'Intel Core i7',
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        return response.data

    def test_agent_registration(self):
        data = self._register_agent()
        self.assertEqual(data['status'], 'PENDING')
        self.assertIn('agent_uuid', data)
        self.assertIn('agent_key', data)

    def test_agent_heartbeat_requires_active(self):
        data = self._register_agent()
        agent_client = APIClient()
        agent_client.credentials(
            HTTP_X_AGENT_UUID=data['agent_uuid'],
            HTTP_X_AGENT_KEY=data['agent_key'],
        )
        response = agent_client.post('/api/v1/agents/heartbeat/', {})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_agent_approve_and_heartbeat(self):
        data = self._register_agent()
        agent = MonitoringAgent.objects.get(agent_uuid=data['agent_uuid'])
        device = approve_agent(agent, self.user, {
            'device_type': self.device_type.id,
            'name': 'Test PC',
            'department': self.dept.id,
        })

        agent_client = APIClient()
        agent_client.credentials(
            HTTP_X_AGENT_UUID=data['agent_uuid'],
            HTTP_X_AGENT_KEY=data['agent_key'],
        )
        response = agent_client.post('/api/v1/agents/heartbeat/', {'agent_version': '1.0.0'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        device.refresh_from_db()
        self.assertEqual(device.status, Device.Status.ONLINE)
        self.assertIsNotNone(device.last_seen_at)

    def test_agent_metrics_and_cpu_alert(self):
        data = self._register_agent()
        agent = MonitoringAgent.objects.get(agent_uuid=data['agent_uuid'])
        approve_agent(agent, self.user, {'device_type': self.device_type.id, 'name': 'Test PC'})

        agent_client = APIClient()
        agent_client.credentials(
            HTTP_X_AGENT_UUID=data['agent_uuid'],
            HTTP_X_AGENT_KEY=data['agent_key'],
        )
        response = agent_client.post('/api/v1/agents/metrics/', {
            'cpu_usage': 95,
            'ram_total_mb': 16000,
            'ram_used_mb': 8000,
            'ram_percent': 50,
            'disk_total_gb': 500,
            'disk_used_gb': 200,
            'disk_percent': 40,
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Alert.objects.filter(device=agent.device, severity='HIGH').exists())

    def test_offline_detection(self):
        data = self._register_agent()
        agent = MonitoringAgent.objects.get(agent_uuid=data['agent_uuid'])
        device = approve_agent(agent, self.user, {'device_type': self.device_type.id, 'name': 'Test PC'})
        device.monitoring_interval = 60
        device.save()

        process_heartbeat(agent)
        agent.last_heartbeat_at = timezone.now() - timezone.timedelta(minutes=10)
        agent.save(update_fields=['last_heartbeat_at'])

        results = check_offline_devices()
        device.refresh_from_db()
        self.assertEqual(device.status, Device.Status.OFFLINE)
        self.assertGreaterEqual(results['offline'], 1)

    def test_alert_acknowledge(self):
        data = self._register_agent()
        agent = MonitoringAgent.objects.get(agent_uuid=data['agent_uuid'])
        approve_agent(agent, self.user, {'device_type': self.device_type.id, 'name': 'Test PC'})
        alert = Alert.objects.create(
            alert_id='ALT-000001',
            device=agent.device,
            title='Test Alert',
            message='Test',
            severity='HIGH',
        )
        response = self.client.post(f'/api/v1/alerts/{alert.id}/acknowledge/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        alert.refresh_from_db()
        self.assertEqual(alert.status, Alert.Status.ACKNOWLEDGED)

    def test_invalid_enrollment_token(self):
        response = self.client.post('/api/v1/agents/register/', {
            'enrollment_token': 'invalid-token',
            'hostname': 'bad-pc',
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_generate_enrollment_token(self):
        response = self.client.post('/api/v1/enrollment-tokens/generate/', {'label': 'Deploy'})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('token', response.data)
