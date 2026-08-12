from django.core.management.base import BaseCommand

from apps.monitoring.snmp_service import poll_all_snmp_devices


class Command(BaseCommand):
    help = 'Poll all SNMP-enabled devices'

    def handle(self, *args, **options):
        result = poll_all_snmp_devices()
        self.stdout.write(self.style.SUCCESS(
            f"SNMP poll: {result['polled']} devices ({result['success']} ok, {result['failed']} failed)"
        ))
