from django.test import TestCase
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from apps.accounts.models import Permission, Role, RolePermission, User


class HITMSProductionTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.anon = APIClient()

        self.role = Role.objects.create(name='Prod Admin', code='prod_admin')
        perm, _ = Permission.objects.get_or_create(code='settings.manage', defaults={'name': 'settings.manage'})
        RolePermission.objects.create(role=self.role, permission=perm)
        self.user = User.objects.create_user(username='prodadmin', password='TestPass123!', role=self.role)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {Token.objects.create(user=self.user).key}')

    def test_health_check_public(self):
        response = self.anon.get('/api/v1/health/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('database', response.data)
        self.assertIn('redis', response.data)

    def test_system_status_requires_auth(self):
        response = self.anon.get('/api/v1/system/status/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_system_status_for_admin(self):
        response = self.client.get('/api/v1/system/status/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('counts', response.data)
        self.assertIn('scheduled_tasks', response.data)

    def test_change_password_clears_flag(self):
        self.user.must_change_password = True
        self.user.set_password('OldPassword123!')
        self.user.save()
        response = self.client.post('/api/v1/auth/change-password/', {
            'current_password': 'OldPassword123!',
            'new_password': 'NewPassword456!',
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertFalse(self.user.must_change_password)
