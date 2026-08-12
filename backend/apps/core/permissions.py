from rest_framework import permissions


class HasPermission(permissions.BasePermission):
    """Check if user has a specific permission code via their role."""

    permission_code = None

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.is_superuser:
            return True
        code = getattr(view, 'required_permission', None) or self.permission_code
        if not code:
            return True
        return request.user.has_permission(code)


def permission_required(code):
    """Factory for permission classes."""

    class _Permission(HasPermission):
        permission_code = code

    _Permission.__name__ = f'Permission_{code.replace(".", "_")}'
    return _Permission
