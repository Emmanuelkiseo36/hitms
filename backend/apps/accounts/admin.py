from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import LoginAttempt, PasswordResetToken, Permission, Role, RolePermission, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'role', 'department', 'is_active_account']
    list_filter = ['role', 'department', 'is_active_account']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('HITMS', {'fields': ('role', 'department', 'phone', 'job_title', 'is_active_account', 'must_change_password')}),
    )


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'is_system']


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'module']


admin.site.register(RolePermission)
admin.site.register(LoginAttempt)
admin.site.register(PasswordResetToken)
