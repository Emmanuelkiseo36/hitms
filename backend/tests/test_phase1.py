from django.test import TestCase
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from apps.accounts.models import Permission, Role, RolePermission, User
from apps.devices.models import DeviceType
from apps.organization.models import Department


class HITMSPhase1Tests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.role = Role.objects.create(name='IT Admin', code='it_admin_test')
        for code in ['devices.view', 'devices.create', 'devices.edit', 'departments.manage']:
            perm, _ = Permission.objects.get_or_create(code=code, defaults={'name': code})
            RolePermission.objects.create(role=self.role, permission=perm)

        self.user = User.objects.create_user(
            username='testadmin', password='TestPass123!', role=self.role
        )
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')

        self.dept = Department.objects.create(name='Test Lab', code='TLAB')
        Role.objects.get_or_create(
            code='dept_officer',
            defaults={'name': 'Department Officer', 'description': 'Default self-registration role'},
        )
        self.device_type = DeviceType.objects.create(
            name='Desktop', code='PC', asset_prefix='HITMS-PC-', is_system=True
        )

    def test_login_success(self):
        client = APIClient()
        response = client.post('/api/v1/auth/login/', {
            'username': 'testadmin', 'password': 'TestPass123!',
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('token', response.data)

    def test_login_invalid_password(self):
        client = APIClient()
        response = client.post('/api/v1/auth/login/', {
            'username': 'testadmin', 'password': 'wrong',
        })
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_user_registration(self):
        client = APIClient()
        response = client.post('/api/v1/auth/register/', {
            'username': 'newstaff',
            'email': 'newstaff@hospital.test',
            'password': 'SecurePass123!',
            'password_confirm': 'SecurePass123!',
            'first_name': 'New',
            'last_name': 'Staff',
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('token', response.data)
        self.assertEqual(response.data['user']['username'], 'newstaff')
        self.assertTrue(User.objects.filter(username='newstaff').exists())

    def test_password_reset_flow(self):
        client = APIClient()
        response = client.post('/api/v1/auth/password-reset/', {
            'identifier': 'testadmin',
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('reset_token', response.data)

        reset_response = client.post('/api/v1/auth/password-reset/confirm/', {
            'token': response.data['reset_token'],
            'new_password': 'NewSecurePass123!',
            'password_confirm': 'NewSecurePass123!',
        }, format='json')
        self.assertEqual(reset_response.status_code, status.HTTP_200_OK)

        login_response = client.post('/api/v1/auth/login/', {
            'username': 'testadmin',
            'password': 'NewSecurePass123!',
        })
        self.assertEqual(login_response.status_code, status.HTTP_200_OK)

    def test_unauthorized_device_list(self):
        client = APIClient()
        response = client.get('/api/v1/devices/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_register_device(self):
        response = self.client.post('/api/v1/devices/', {
            'name': 'Test PC',
            'device_type': self.device_type.id,
            'auto_generate_asset_id': True,
            'department': self.dept.id,
            'monitoring_enabled': False,
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(response.data['asset_id'].startswith('HITMS-PC-'))

    def test_duplicate_asset_id(self):
        self.client.post('/api/v1/devices/', {
            'name': 'PC One',
            'device_type': self.device_type.id,
            'auto_generate_asset_id': True,
        }, format='json')
        response = self.client.post('/api/v1/devices/', {
            'name': 'PC Two',
            'device_type': self.device_type.id,
            'auto_generate_asset_id': False,
            'asset_id': 'HITMS-PC-0001',
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_department(self):
        response = self.client.post('/api/v1/departments/', {
            'name': 'Radiology', 'code': 'RAD2',
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_generate_asset_id(self):
        response = self.client.post('/api/v1/devices/generate-asset-id/', {
            'device_type': self.device_type.id,
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('asset_id', response.data)

    def test_health_check(self):
        response = self.client.get('/api/v1/health/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
