import uuid

from django.db import migrations, models


def populate_qr_identifiers(apps, schema_editor):
    Device = apps.get_model('devices', 'Device')
    for device in Device.objects.all():
        device.qr_identifier = uuid.uuid4()
        device.save(update_fields=['qr_identifier'])


class Migration(migrations.Migration):

    dependencies = [
        ('devices', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='device',
            name='qr_identifier',
            field=models.UUIDField(default=uuid.uuid4, editable=False, null=True),
        ),
        migrations.RunPython(populate_qr_identifiers, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='device',
            name='qr_identifier',
            field=models.UUIDField(default=uuid.uuid4, editable=False, unique=True),
        ),
    ]
