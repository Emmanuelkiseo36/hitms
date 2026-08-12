from .base import *  # noqa: F401,F403
import os

DEBUG = False

# Set USE_HTTPS=false for initial LAN deployment without TLS certificates.
# Enable HTTPS (recommended) once hospital CA or Let's Encrypt internal cert is ready.
USE_HTTPS = os.environ.get('USE_HTTPS', 'True').lower() == 'true'

if USE_HTTPS:
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
else:
    SECURE_SSL_REDIRECT = False
    SESSION_COOKIE_SECURE = False
    CSRF_COOKIE_SECURE = False
