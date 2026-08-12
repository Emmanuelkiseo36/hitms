from django.core.management.base import BaseCommand

from apps.monitoring.services import check_offline_devices


class Command(BaseCommand):
    help = 'Run monitoring cycle: check offline devices and update statuses'

    def handle(self, *args, **options):
        results = check_offline_devices()
        self.stdout.write(self.style.SUCCESS(f'Monitoring cycle complete: {results}'))
