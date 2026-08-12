import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('devices', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='DeviceAvailabilityDaily',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('date', models.DateField(db_index=True)),
                ('online_minutes', models.PositiveIntegerField(default=0)),
                ('offline_minutes', models.PositiveIntegerField(default=0)),
                ('availability_percent', models.FloatField(default=0)),
                ('device', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='availability_daily',
                    to='devices.device',
                )),
            ],
            options={
                'ordering': ['-date'],
                'unique_together': {('device', 'date')},
            },
        ),
        migrations.CreateModel(
            name='MetricAggregate',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('period_start', models.DateTimeField(db_index=True)),
                ('period_end', models.DateTimeField()),
                ('cpu_avg', models.FloatField(default=0)),
                ('cpu_max', models.FloatField(default=0)),
                ('ram_avg', models.FloatField(default=0)),
                ('ram_max', models.FloatField(default=0)),
                ('disk_avg', models.FloatField(default=0)),
                ('sample_count', models.PositiveIntegerField(default=0)),
                ('device', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='metric_aggregates',
                    to='devices.device',
                )),
            ],
            options={
                'ordering': ['-period_start'],
                'indexes': [models.Index(fields=['device', '-period_start'], name='analytics_m_device__8f3b0d_idx')],
                'unique_together': {('device', 'period_start')},
            },
        ),
    ]
