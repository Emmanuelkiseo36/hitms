from typing import Any, Optional

from django.contrib.auth import get_user_model

from .models import AuditLog

User = get_user_model()


def log_audit(
    user: Optional[User] = None,
    action: str = '',
    resource: str = '',
    resource_id: str = '',
    ip_address: Optional[str] = None,
    before_value: Any = None,
    after_value: Any = None,
    details: str = '',
) -> AuditLog:
    return AuditLog.objects.create(
        user=user,
        username=user.username if user else '',
        action=action,
        resource=resource,
        resource_id=str(resource_id),
        ip_address=ip_address,
        before_value=before_value,
        after_value=after_value,
        details=details,
    )
