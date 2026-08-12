from django.test import TestCase
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from apps.accounts.models import Permission, Role, RolePermission, User
from apps.customization.models import DEFAULT_DASHBOARD_WIDGETS, PageLayout, WidgetDefinition


class HITMSPhase5Tests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.role = Role.objects.create(name='Settings Admin', code='settings_admin')
        for code in ['settings.manage', 'system.customize']:
            perm, _ = Permission.objects.get_or_create(code=code, defaults={'name': code})
            RolePermission.objects.create(role=self.role, permission=perm)

        self.user = User.objects.create_user(username='settingsadmin', password='TestPass123!', role=self.role)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {Token.objects.create(user=self.user).key}')

        WidgetDefinition.objects.create(code='stat_total_devices', name='Total Devices', category='stats')
        PageLayout.objects.create(page_key='dashboard', title='Dashboard', widgets=DEFAULT_DASHBOARD_WIDGETS)

    def test_dashboard_layout_get(self):
        response = self.client.get('/api/v1/layouts/dashboard/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('layout', response.data)
        self.assertGreater(len(response.data['layout']['widgets']), 0)

    def test_dashboard_layout_update(self):
        widgets = [{'code': 'stat_total_devices', 'visible': False, 'order': 0, 'column': 0}]
        response = self.client.put('/api/v1/layouts/dashboard/', {'widgets': widgets}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        layout = PageLayout.objects.get(page_key='dashboard')
        self.assertFalse(layout.widgets[0]['visible'])

    def test_theme_update(self):
        response = self.client.put('/api/v1/theme/', {'hospital_name': 'Test Hospital'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['hospital_name'], 'Test Hospital')

    def test_settings_overview(self):
        response = self.client.get('/api/v1/settings/overview/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('widgets', response.data)

    def test_widget_definitions_list(self):
        response = self.client.get('/api/v1/widgets/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data['results']), 1)
