from django.test import TestCase
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from apps.accounts.models import Permission, Role, RolePermission, User
from apps.devices.models import Device, DeviceType
from apps.maintenance.models import MaintenanceTicket
from apps.organization.models import Department


class HITMSPhase3Tests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.role = Role.objects.create(name='IT Admin', code='it_admin_p3')
        for code in ['maintenance.view', 'maintenance.create', 'maintenance.manage', 'audit.view']:
            perm, _ = Permission.objects.get_or_create(code=code, defaults={'name': code})
            RolePermission.objects.create(role=self.role, permission=perm)

        self.user = User.objects.create_user(username='p3admin', password='TestPass123!', role=self.role)
        self.technician = User.objects.create_user(username='p3tech', password='TestPass123!', role=self.role)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {Token.objects.create(user=self.user).key}')

        self.dept = Department.objects.create(name='IT', code='ITP3')
        self.device_type = DeviceType.objects.create(name='PC', code='PCP3', asset_prefix='HITMS-PC-')
        self.device = Device.objects.create(
            asset_id='HITMS-PC-0099', name='Test PC', device_type=self.device_type, created_by=self.user
        )

    def test_create_ticket(self):
        response = self.client.post('/api/v1/tickets/', {
            'title': 'Printer not working',
            'description': 'Pharmacy printer offline',
            'device': self.device.id,
            'department': self.dept.id,
            'priority': 'HIGH',
            'category': 'PRINTER',
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(response.data['ticket_id'].startswith('TKT-'))

    def test_assign_and_resolve_ticket(self):
        ticket = MaintenanceTicket.objects.create(
            ticket_id='TKT-000099',
            title='Test issue',
            description='Test',
            device=self.device,
            reporter=self.user,
            status=MaintenanceTicket.Status.OPEN,
        )
        assign_resp = self.client.post(f'/api/v1/tickets/{ticket.id}/assign/', {
            'assigned_technician': self.technician.id,
        })
        self.assertEqual(assign_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(assign_resp.data['status'], 'ASSIGNED')

        resolve_resp = self.client.post(f'/api/v1/tickets/{ticket.id}/update_status/', {
            'status': 'RESOLVED',
            'resolution_notes': 'Fixed the issue',
        })
        self.assertEqual(resolve_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resolve_resp.data['status'], 'RESOLVED')

    def test_maintenance_summary(self):
        response = self.client.get('/api/v1/maintenance/summary/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('open_count', response.data)

    def test_audit_logs(self):
        response = self.client.get('/api/v1/audit-logs/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
