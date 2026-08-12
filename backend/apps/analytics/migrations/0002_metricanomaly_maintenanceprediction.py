import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('analytics', '0001_initial'),
        ('devices', '0002_device_qr_identifier'),
    ]

    operations = [
        migrations.CreateModel(
            name='MetricAnomaly',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('metric_type', models.CharField(
                    choices=[('CPU', 'CPU Usage'), ('RAM', 'RAM Usage'), ('DISK', 'Disk Usage')],
                    max_length=10,
                )),
                ('detected_at', models.DateTimeField(db_index=True)),
                ('observed_value', models.FloatField()),
                ('expected_value', models.FloatField()),
                ('deviation_score', models.FloatField(help_text='Z-score or deviation multiplier')),
                ('severity', models.CharField(
                    choices=[('LOW', 'Low'), ('MEDIUM', 'Medium'), ('HIGH', 'High')],
                    default='MEDIUM',
                    max_length=10,
                )),
                ('status', models.CharField(
                    choices=[('OPEN', 'Open'), ('ACKNOWLEDGED', 'Acknowledged'), ('RESOLVED', 'Resolved')],
                    default='OPEN',
                    max_length=20,
                )),
                ('message', models.TextField()),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('device', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='anomalies',
                    to='devices.device',
                )),
            ],
            options={
                'ordering': ['-detected_at'],
                'indexes': [
                    models.Index(fields=['device', '-detected_at'], name='analytics_m_device__a1b2c3_idx'),
                    models.Index(fields=['status'], name='analytics_m_status_4d5e6f_idx'),
                ],
            },
        ),
        migrations.CreateModel(
            name='MaintenancePrediction',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('predicted_issue', models.CharField(max_length=100)),
                ('confidence', models.FloatField(help_text='0.0 to 1.0')),
                ('predicted_date', models.DateField()),
                ('basis', models.TextField()),
                ('is_active', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('device', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='predictions',
                    to='devices.device',
                )),
            ],
            options={
                'ordering': ['predicted_date'],
            },
        ),
    ]
