"""Settings for free-tier cloud testing (e.g. Render.com)."""
import os

from .production import *  # noqa: F401,F403

DEBUG = False
USE_HTTPS = True

USE_SQLITE = True
USE_INMEMORY_CHANNELS = True

SERVE_SPA = True
SPA_ROOT = BASE_DIR / 'spa'  # noqa: F405

render_host = os.environ.get('RENDER_EXTERNAL_HOSTNAME', '')
if render_host:
    ALLOWED_HOSTS = [render_host, '.onrender.com']
    CSRF_TRUSTED_ORIGINS = [f'https://{render_host}']
    CORS_ALLOWED_ORIGINS = [f'https://{render_host}']
else:
    extra_hosts = os.environ.get('DJANGO_ALLOWED_HOSTS', '')
    if extra_hosts:
        ALLOWED_HOSTS = [h.strip() for h in extra_hosts.split(',') if h.strip()]

# SQLite file on Render disk (resets on redeploy; seed_data runs at startup).
DATABASES = {  # noqa: F405
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',  # noqa: F405
    }
}

CHANNEL_LAYERS = {  # noqa: F405
    'default': {
        'BACKEND': 'channels.layers.InMemoryChannelLayer',
    },
}
