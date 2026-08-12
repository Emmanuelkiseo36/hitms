from django.core.management.base import BaseCommand
from django.db import transaction

from apps.accounts.models import Permission, Role, RolePermission, User
from apps.customization.models import FeatureFlag, ThemeConfig
from apps.devices.models import AssetIdSequence, Device, DeviceType
from apps.organization.models import Building, Department, Floor, Room


PERMISSIONS = [
    ('users.view', 'View Users', 'accounts'),
    ('users.create', 'Create Users', 'accounts'),
    ('users.edit', 'Edit Users', 'accounts'),
    ('users.delete', 'Delete Users', 'accounts'),
    ('roles.view', 'View Roles', 'accounts'),
    ('departments.manage', 'Manage Departments', 'organization'),
    ('locations.manage', 'Manage Locations', 'organization'),
    ('devices.view', 'View Devices', 'devices'),
    ('devices.create', 'Register Devices', 'devices'),
    ('devices.edit', 'Edit Devices', 'devices'),
    ('devices.delete', 'Delete Devices', 'devices'),
    ('devices.manage_types', 'Manage Device Types', 'devices'),
    ('alerts.view', 'View Alerts', 'alerts'),
    ('alerts.manage', 'Manage Alerts', 'alerts'),
    ('maintenance.view', 'View Maintenance', 'maintenance'),
    ('maintenance.create', 'Create Tickets', 'maintenance'),
    ('maintenance.manage', 'Manage Maintenance', 'maintenance'),
    ('reports.view', 'View Reports', 'reports'),
    ('reports.generate', 'Generate Reports', 'reports'),
    ('audit.view', 'View Audit Logs', 'audit'),
    ('system.customize', 'System Customization', 'customization'),
    ('settings.manage', 'Manage Settings', 'settings'),
]

ROLES = {
    'super_admin': {
        'name': 'Super Administrator',
        'permissions': [p[0] for p in PERMISSIONS],
    },
    'it_admin': {
        'name': 'IT Administrator',
        'permissions': [
            'users.view', 'users.create', 'users.edit',
            'roles.view', 'departments.manage', 'locations.manage',
            'devices.view', 'devices.create', 'devices.edit', 'devices.delete', 'devices.manage_types',
            'alerts.view', 'alerts.manage',
            'maintenance.view', 'maintenance.create', 'maintenance.manage',
            'reports.view', 'reports.generate', 'audit.view', 'settings.manage', 'system.customize',
        ],
    },
    'technician': {
        'name': 'IT Technician',
        'permissions': [
            'devices.view', 'alerts.view',
            'maintenance.view', 'maintenance.create', 'maintenance.manage',
        ],
    },
    'dept_officer': {
        'name': 'Department Officer',
        'permissions': [
            'devices.view', 'maintenance.view', 'maintenance.create',
        ],
    },
    'auditor': {
        'name': 'Auditor',
        'permissions': [
            'devices.view', 'alerts.view', 'maintenance.view',
            'reports.view', 'audit.view',
        ],
    },
}

DEVICE_TYPES = [
    ('Desktop', 'PC', 'HITMS-PC-'),
    ('Laptop', 'LAP', 'HITMS-LAP-'),
    ('Server', 'SRV', 'HITMS-SRV-'),
    ('Printer', 'PRN', 'HITMS-PRN-'),
    ('Router', 'RTR', 'HITMS-RTR-'),
    ('Switch', 'SW', 'HITMS-SW-'),
    ('Access Point', 'AP', 'HITMS-AP-'),
    ('Firewall', 'FW', 'HITMS-FW-'),
    ('UPS', 'UPS', 'HITMS-UPS-'),
    ('Storage Device', 'STG', 'HITMS-STG-'),
    ('Other', 'OTH', 'HITMS-OTH-'),
]

DEPARTMENTS = [
    ('Administration', 'ADMIN'),
    ('Laboratory', 'LAB'),
    ('Pharmacy', 'PHARM'),
    ('Radiology', 'RAD'),
    ('Records', 'REC'),
    ('Emergency', 'ER'),
    ('Accounts', 'ACC'),
    ('Human Resources', 'HR'),
    ('IT Department', 'IT'),
]

FEATURES = [
    ('device_monitoring', 'Device Monitoring', True, True),
    ('asset_management', 'Asset Management', True, True),
    ('maintenance', 'Maintenance', True, True),
    ('network_monitoring', 'Network Monitoring', True, False),
    ('printer_monitoring', 'Printer Monitoring', True, False),
    ('ai_analytics', 'AI Analytics', False, False),
    ('qr_management', 'QR Management', True, False),
    ('warranty_management', 'Warranty Management', True, False),
    ('analytics', 'Analytics', True, False),
    ('alerts', 'Alerts', True, True),
]


class Command(BaseCommand):
    help = 'Seed HITMS database with roles, permissions, admin users, and reference data'

    @transaction.atomic
    def handle(self, *args, **options):
        FeatureFlag.objects.filter(code='demo_mode').delete()
        Device.objects.filter(is_demo=True).update(is_demo=False)

        self.stdout.write('Seeding permissions...')
        perm_map = {}
        for code, name, module in PERMISSIONS:
            perm, _ = Permission.objects.get_or_create(
                code=code, defaults={'name': name, 'module': module}
            )
            perm_map[code] = perm

        self.stdout.write('Seeding roles...')
        role_map = {}
        for code, data in ROLES.items():
            role, _ = Role.objects.get_or_create(
                code=code,
                defaults={'name': data['name'], 'is_system': True},
            )
            role_map[code] = role
            for perm_code in data['permissions']:
                RolePermission.objects.get_or_create(
                    role=role, permission=perm_map[perm_code]
                )

        self.stdout.write('Seeding users...')
        users_data = [
            ('superadmin', 'super_admin', 'Super', 'Admin'),
            ('itadmin', 'it_admin', 'IT', 'Administrator'),
            ('technician', 'technician', 'John', 'Technician'),
            ('deptofficer', 'dept_officer', 'Jane', 'Officer'),
            ('auditor', 'auditor', 'Audit', 'User'),
        ]
        default_password = 'ChangeMe123!'
        for username, role_code, first, last in users_data:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': f'{username}@hitms.local',
                    'first_name': first,
                    'last_name': last,
                    'role': role_map[role_code],
                    'must_change_password': True,
                    'is_active_account': True,
                },
            )
            if created:
                user.set_password(default_password)
                user.save()
                self.stdout.write(f'  Created user: {username}')

        self.stdout.write('Seeding device types...')
        type_map = {}
        for name, code, prefix in DEVICE_TYPES:
            dt, _ = DeviceType.objects.get_or_create(
                code=code,
                defaults={'name': name, 'asset_prefix': prefix, 'is_system': True},
            )
            type_map[code] = dt
            AssetIdSequence.objects.get_or_create(device_type=dt, defaults={'last_number': 0})

        self.stdout.write('Seeding departments...')
        dept_map = {}
        for name, code in DEPARTMENTS:
            dept, _ = Department.objects.get_or_create(
                code=code, defaults={'name': name}
            )
            dept_map[code] = dept

        self.stdout.write('Seeding locations...')
        building, _ = Building.objects.get_or_create(
            code='MAIN', defaults={'name': 'Main Hospital Building', 'address': 'Hospital Campus'}
        )
        floor1, _ = Floor.objects.get_or_create(
            building=building, name='Ground Floor', defaults={'level_number': 0}
        )
        Floor.objects.get_or_create(
            building=building, name='First Floor', defaults={'level_number': 1}
        )
        for room_name in ['Reception', 'Server Room', 'IT Office']:
            Room.objects.get_or_create(floor=floor1, name=room_name)

        self.stdout.write('Seeding feature flags...')
        feature_map = {}
        for code, name, enabled, is_core in FEATURES:
            ff, _ = FeatureFlag.objects.get_or_create(
                code=code,
                defaults={'name': name, 'is_enabled': enabled, 'is_core': is_core},
            )
            feature_map[code] = ff

        alerts = feature_map.get('alerts')
        analytics = feature_map.get('analytics')
        device_mon = feature_map.get('device_monitoring')
        if alerts and device_mon:
            alerts.depends_on.add(device_mon)
        if analytics and device_mon:
            analytics.depends_on.add(device_mon)

        ThemeConfig.objects.get_or_create(
            is_active=True,
            defaults={
                'hospital_name': 'Demo Hospital',
                'system_name': 'HITMS',
                'dashboard_title': 'Hospital IT Infrastructure',
            },
        )

        self.stdout.write('Seeding dashboard widgets and layout...')
        from apps.customization.models import DEFAULT_DASHBOARD_WIDGETS, PageLayout, WidgetDefinition

        widget_defs = [
            ('stat_total_devices', 'Total Devices', 'stats', 'Total registered IT assets'),
            ('stat_online', 'Online Devices', 'stats', 'Devices currently online'),
            ('stat_offline', 'Offline Devices', 'stats', 'Devices currently offline'),
            ('stat_warning', 'Warning Devices', 'stats', 'Devices in warning state'),
            ('stat_alerts', 'Active Alerts', 'stats', 'Open alert count'),
            ('recent_devices', 'Recent Devices', 'list', 'Recently registered devices'),
            ('system_status', 'System Status', 'status', 'Platform health summary'),
        ]
        for code, name, category, description in widget_defs:
            WidgetDefinition.objects.get_or_create(
                code=code,
                defaults={'name': name, 'category': category, 'description': description},
            )

        PageLayout.objects.get_or_create(
            page_key='dashboard',
            defaults={'title': 'Dashboard', 'widgets': DEFAULT_DASHBOARD_WIDGETS},
        )

        self.stdout.write('Seeding alert rules...')
        from apps.alerts.models import AlertRule
        alert_rules = [
            ('CPU Usage High', AlertRule.RuleType.CPU_HIGH, 90, AlertRule.Severity.HIGH),
            ('RAM Usage High', AlertRule.RuleType.RAM_HIGH, 90, AlertRule.Severity.HIGH),
            ('Disk Usage High', AlertRule.RuleType.DISK_HIGH, 85, AlertRule.Severity.MEDIUM),
            ('Device Offline', AlertRule.RuleType.DEVICE_OFFLINE, 0, AlertRule.Severity.HIGH),
        ]
        for name, rule_type, threshold, severity in alert_rules:
            AlertRule.objects.get_or_create(
                name=name,
                defaults={
                    'rule_type': rule_type,
                    'threshold': threshold,
                    'severity': severity,
                    'is_enabled': True,
                },
            )

        from apps.monitoring.models import MonitoringConfig
        MonitoringConfig.get()

        self.stdout.write('Live mode ready — register devices via the UI.')

        self.stdout.write('Seeding sample maintenance tickets...')
        from apps.maintenance.models import MaintenanceSchedule, MaintenanceTicket
        from apps.maintenance.services import generate_ticket_id, log_history
        from django.utils import timezone
        from datetime import timedelta

        admin_user = User.objects.get(username='itadmin')
        sample_device = Device.objects.filter(deleted_at__isnull=True).first()
        technician = User.objects.get(username='technician')
        if sample_device and not MaintenanceTicket.objects.exists():
            ticket = MaintenanceTicket.objects.create(
                ticket_id=generate_ticket_id(),
                device=sample_device,
                reporter=admin_user,
                department=dept_map['IT'],
                title='Workstation running slowly',
                description='IT admin PC experiencing slow performance during peak hours.',
                priority=MaintenanceTicket.Priority.MEDIUM,
                category=MaintenanceTicket.Category.PERFORMANCE,
                assigned_technician=technician,
                status=MaintenanceTicket.Status.ASSIGNED,
                assigned_at=timezone.now(),
            )
            log_history(ticket, admin_user, 'CREATED', '', ticket.status)

            MaintenanceSchedule.objects.get_or_create(
                device=sample_device,
                title='Monthly health check',
                defaults={
                    'description': 'Routine system health verification',
                    'frequency': MaintenanceSchedule.Frequency.MONTHLY,
                    'next_due_date': (timezone.now() + timedelta(days=14)).date(),
                    'assigned_technician': technician,
                    'created_by': admin_user,
                },
            )

        self.stdout.write('Seeding authorized network ranges...')
        from apps.discovery.models import AuthorizedNetworkRange

        AuthorizedNetworkRange.objects.get_or_create(
            cidr='192.168.1.0/24',
            defaults={
                'name': 'Hospital LAN',
                'description': 'Primary hospital IT network segment',
                'created_by': admin_user,
            },
        )

        self.stdout.write(self.style.SUCCESS('Seed data created successfully.'))
        self.stdout.write(f'Initial password for seeded users: {default_password}')
