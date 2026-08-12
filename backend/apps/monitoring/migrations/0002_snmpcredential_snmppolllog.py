import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('devices', '0002_device_qr_identifier'),
        ('monitoring', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='SnmpCredential',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=200)),
                ('version', models.CharField(
                    choices=[('v2c', 'SNMP v2c')],
                    default='v2c',
                    max_length=10,
                )),
                ('community_encrypted', models.TextField(help_text='Fernet-encrypted community string')),
                ('port', models.PositiveIntegerField(default=161)),
                ('is_active', models.BooleanField(default=True)),
                ('last_poll_at', models.DateTimeField(blank=True, null=True)),
                ('last_poll_status', models.CharField(blank=True, max_length=20)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('device', models.OneToOneField(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='snmp_credential',
                    to='devices.device',
                )),
            ],
            options={
                'ordering': ['name'],
            },
        ),
        migrations.CreateModel(
            name='SnmpPollLog',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('polled_at', models.DateTimeField(auto_now_add=True)),
                ('success', models.BooleanField(default=False)),
                ('sys_name', models.CharField(blank=True, max_length=255)),
                ('sys_uptime', models.BigIntegerField(blank=True, null=True)),
                ('error_message', models.TextField(blank=True)),
                ('device', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='snmp_polls',
                    to='devices.device',
                )),
            ],
            options={
                'ordering': ['-polled_at'],
            },
        ),
    ]
