import os

from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hitms.settings.development')

app = Celery('hitms')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
