import base64
import hashlib

from cryptography.fernet import Fernet
from django.conf import settings


def _derive_key() -> bytes:
    raw = settings.SNMP_ENCRYPTION_KEY or 'hitms-default-snmp-key-change-in-production'
    digest = hashlib.sha256(raw.encode()).digest()
    return base64.urlsafe_b64encode(digest)


def encrypt_value(plain: str) -> str:
    return Fernet(_derive_key()).encrypt(plain.encode()).decode()


def decrypt_value(token: str) -> str:
    return Fernet(_derive_key()).decrypt(token.encode()).decode()
