from django.contrib.auth import authenticate
from django.db.models import Q
from django.utils import timezone
from datetime import timedelta
import secrets

from rest_framework import serializers, status
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework.views import APIView

from apps.audit.services import log_audit

from .models import LoginAttempt, PasswordResetToken, User


class LoginThrottle(AnonRateThrottle):
    scope = 'login'


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)


class UserSerializer(serializers.ModelSerializer):
    role_name = serializers.CharField(source='role.name', read_only=True)
    role_code = serializers.CharField(source='role.code', read_only=True)
    department_name = serializers.CharField(source='department.name', read_only=True)
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'role', 'role_name', 'role_code', 'department', 'department_name',
            'phone', 'job_title', 'is_active_account', 'must_change_password',
            'permissions', 'last_login', 'date_joined',
        ]
        read_only_fields = ['id', 'last_login', 'date_joined']

    def get_permissions(self, obj):
        return obj.get_permissions()


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=10)


class RegisterSerializer(serializers.Serializer):
    username = serializers.RegexField(
        r'^[a-zA-Z0-9_]+$',
        max_length=150,
        error_messages={'invalid': 'Username may only contain letters, numbers, and underscores.'},
    )
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=10)
    password_confirm = serializers.CharField(write_only=True, min_length=10)
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    job_title = serializers.CharField(max_length=100, required=False, allow_blank=True)
    phone = serializers.CharField(max_length=30, required=False, allow_blank=True)

    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError('This username is already taken.')
        return value

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError('This email is already registered.')
        return value

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({'password_confirm': 'Passwords do not match.'})
        return attrs


class RegisterView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [LoginThrottle]

    def post(self, request):
        from .models import Role

        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        default_role = Role.objects.filter(code='dept_officer').first()
        if not default_role:
            return Response(
                {'error': 'registration_unavailable', 'message': 'Registration is not available right now.'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        user = User.objects.create_user(
            username=data['username'],
            email=data['email'],
            password=data['password'],
            first_name=data['first_name'],
            last_name=data['last_name'],
            role=default_role,
            job_title=data.get('job_title', ''),
            phone=data.get('phone', ''),
            is_active_account=True,
            must_change_password=False,
        )

        token = Token.objects.create(user=user)
        ip = request.META.get('REMOTE_ADDR')
        user.last_login_ip = ip
        user.last_login = timezone.now()
        user.save(update_fields=['last_login_ip', 'last_login'])

        log_audit(
            user=user,
            action='USER_REGISTER',
            resource='user',
            resource_id=str(user.id),
            ip_address=ip,
        )

        return Response({
            'token': token.key,
            'user': UserSerializer(user).data,
            'message': 'Account created successfully.',
        }, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [LoginThrottle]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        username = serializer.validated_data['username']
        password = serializer.validated_data['password']
        ip = request.META.get('REMOTE_ADDR')

        user = authenticate(request, username=username, password=password)
        success = user is not None and user.is_active_account

        LoginAttempt.objects.create(
            username=username,
            ip_address=ip,
            success=success,
            user_agent=request.META.get('HTTP_USER_AGENT', '')[:500],
        )

        if not success:
            return Response(
                {'error': 'invalid_credentials', 'message': 'Invalid username or password.'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        token, _ = Token.objects.get_or_create(user=user)
        user.last_login_ip = ip
        user.last_login = timezone.now()
        user.save(update_fields=['last_login_ip', 'last_login'])

        log_audit(
            user=user,
            action='LOGIN',
            resource='user',
            resource_id=str(user.id),
            ip_address=ip,
        )

        return Response({
            'token': token.key,
            'user': UserSerializer(user).data,
        })


class LogoutView(APIView):
    def post(self, request):
        Token.objects.filter(user=request.user).delete()
        log_audit(
            user=request.user,
            action='LOGOUT',
            resource='user',
            resource_id=str(request.user.id),
            ip_address=request.META.get('REMOTE_ADDR'),
        )
        return Response({'message': 'Logged out successfully.'})


class MeView(APIView):
    def get(self, request):
        return Response(UserSerializer(request.user).data)


class ChangePasswordView(APIView):
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        if not request.user.check_password(serializer.validated_data['current_password']):
            return Response(
                {'error': 'invalid_password', 'message': 'Current password is incorrect.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        request.user.set_password(serializer.validated_data['new_password'])
        request.user.must_change_password = False
        request.user.save()

        log_audit(
            user=request.user,
            action='PASSWORD_CHANGE',
            resource='user',
            resource_id=str(request.user.id),
            ip_address=request.META.get('REMOTE_ADDR'),
        )

        return Response({'message': 'Password changed successfully.'})


class PasswordResetRequestSerializer(serializers.Serializer):
    identifier = serializers.CharField(
        help_text='Username or email address',
        max_length=254,
    )


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField(max_length=128)
    new_password = serializers.CharField(write_only=True, min_length=10)
    password_confirm = serializers.CharField(write_only=True, min_length=10)

    def validate(self, attrs):
        if attrs['new_password'] != attrs['password_confirm']:
            raise serializers.ValidationError({'password_confirm': 'Passwords do not match.'})
        return attrs


def _create_password_reset_token(user: User) -> str:
    PasswordResetToken.objects.filter(user=user, used=False).update(used=True)
    token = secrets.token_urlsafe(32)
    PasswordResetToken.objects.create(
        user=user,
        token=token,
        expires_at=timezone.now() + timedelta(hours=1),
    )
    return token


class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [LoginThrottle]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        identifier = serializer.validated_data['identifier'].strip()

        user = User.objects.filter(
            Q(username__iexact=identifier) | Q(email__iexact=identifier),
            is_active_account=True,
        ).first()

        generic_message = (
            'If an account with that username or email exists, a password reset link has been generated.'
        )

        if not user:
            return Response({'message': generic_message})

        token = _create_password_reset_token(user)
        log_audit(
            user=user,
            action='PASSWORD_RESET_REQUEST',
            resource='user',
            resource_id=str(user.id),
            ip_address=request.META.get('REMOTE_ADDR'),
        )

        return Response({
            'message': generic_message,
            'reset_token': token,
            'expires_in_minutes': 60,
        })


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [LoginThrottle]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        reset = PasswordResetToken.objects.select_related('user').filter(
            token=data['token'],
            used=False,
            expires_at__gt=timezone.now(),
        ).first()

        if not reset:
            return Response(
                {'error': 'invalid_token', 'message': 'Reset link is invalid or has expired.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = reset.user
        if not user.is_active_account:
            return Response(
                {'error': 'account_inactive', 'message': 'This account is not active.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.set_password(data['new_password'])
        user.must_change_password = False
        user.save()
        reset.used = True
        reset.save(update_fields=['used'])
        Token.objects.filter(user=user).delete()

        log_audit(
            user=user,
            action='PASSWORD_RESET',
            resource='user',
            resource_id=str(user.id),
            ip_address=request.META.get('REMOTE_ADDR'),
        )

        return Response({'message': 'Password reset successfully. You can now sign in.'})
