from rest_framework import serializers, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.permissions import permission_required

from .models import (
    CustomFieldDefinition,
    DEFAULT_DASHBOARD_WIDGETS,
    FeatureFlag,
    PageLayout,
    ThemeConfig,
    WidgetDefinition,
)


class FeatureFlagSerializer(serializers.ModelSerializer):
    dependents = serializers.SerializerMethodField()

    class Meta:
        model = FeatureFlag
        fields = ['id', 'code', 'name', 'description', 'is_enabled', 'is_core', 'dependents']

    def get_dependents(self, obj):
        return list(obj.dependents.values_list('code', flat=True))


class ThemeConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = ThemeConfig
        fields = [
            'hospital_name', 'system_name', 'logo_url', 'favicon_url',
            'primary_color', 'secondary_color', 'dark_mode_default',
            'sidebar_style', 'dashboard_title', 'footer_text',
        ]


class CustomFieldDefinitionSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomFieldDefinition
        fields = [
            'id', 'entity_type', 'field_key', 'label', 'field_type',
            'options', 'is_required', 'is_visible', 'display_order', 'is_active',
        ]


class WidgetDefinitionSerializer(serializers.ModelSerializer):
    class Meta:
        model = WidgetDefinition
        fields = [
            'id', 'code', 'name', 'description', 'category',
            'default_config', 'min_columns', 'is_active',
        ]


class PageLayoutSerializer(serializers.ModelSerializer):
    class Meta:
        model = PageLayout
        fields = ['page_key', 'title', 'widgets', 'is_published', 'updated_at']


class FeatureFlagViewSet(viewsets.ModelViewSet):
    queryset = FeatureFlag.objects.prefetch_related('depends_on', 'dependents').all()
    serializer_class = FeatureFlagSerializer
    permission_classes = [permission_required('settings.manage')]

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.is_core and request.data.get('is_enabled') is False:
            dependents = instance.dependents.filter(is_enabled=True)
            if dependents.exists():
                return Response({
                    'error': 'dependency_conflict',
                    'message': f'{instance.name} cannot be disabled because dependent features are enabled.',
                    'dependents': list(dependents.values('code', 'name')),
                }, status=409)
        return super().update(request, *args, **kwargs)


class ThemeConfigView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        theme = ThemeConfig.objects.filter(is_active=True).first()
        if not theme:
            theme = ThemeConfig.objects.create()
        return Response(ThemeConfigSerializer(theme).data)

    def put(self, request):
        if not request.user.has_permission('settings.manage'):
            return Response({'detail': 'Permission denied.'}, status=403)
        theme = ThemeConfig.objects.filter(is_active=True).first()
        if not theme:
            theme = ThemeConfig.objects.create()
        serializer = ThemeConfigSerializer(theme, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class PublicFeaturesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        flags = FeatureFlag.objects.filter(is_enabled=True).values('code', 'name')
        return Response(list(flags))


class CustomFieldViewSet(viewsets.ModelViewSet):
    queryset = CustomFieldDefinition.objects.filter(is_active=True)
    serializer_class = CustomFieldDefinitionSerializer
    permission_classes = [permission_required('settings.manage')]
    filterset_fields = ['entity_type']

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save(update_fields=['is_active'])


class WidgetDefinitionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = WidgetDefinition.objects.filter(is_active=True)
    serializer_class = WidgetDefinitionSerializer
    permission_classes = [IsAuthenticated]


class DashboardLayoutView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        layout = PageLayout.objects.filter(page_key='dashboard', is_published=True).first()
        if not layout:
            layout = PageLayout.objects.create(
                page_key='dashboard',
                title='Dashboard',
                widgets=DEFAULT_DASHBOARD_WIDGETS,
            )
        widgets = WidgetDefinition.objects.filter(is_active=True)
        return Response({
            'layout': PageLayoutSerializer(layout).data,
            'available_widgets': WidgetDefinitionSerializer(widgets, many=True).data,
        })

    def put(self, request):
        if not request.user.has_permission('settings.manage'):
            return Response({'detail': 'Permission denied.'}, status=403)

        layout, _ = PageLayout.objects.get_or_create(
            page_key='dashboard',
            defaults={'title': 'Dashboard', 'widgets': DEFAULT_DASHBOARD_WIDGETS},
        )
        widgets = request.data.get('widgets', layout.widgets)
        title = request.data.get('title', layout.title)

        valid_codes = set(WidgetDefinition.objects.filter(is_active=True).values_list('code', flat=True))
        cleaned = []
        for item in widgets:
            code = item.get('code')
            if code in valid_codes:
                cleaned.append({
                    'code': code,
                    'visible': bool(item.get('visible', True)),
                    'order': int(item.get('order', 0)),
                    'column': int(item.get('column', 0)),
                })

        layout.title = title
        layout.widgets = cleaned or DEFAULT_DASHBOARD_WIDGETS
        layout.updated_by = request.user
        layout.save()

        return Response(PageLayoutSerializer(layout).data)


class SettingsOverviewView(APIView):
    permission_classes = [permission_required('settings.manage')]

    def get(self, request):
        theme = ThemeConfig.objects.filter(is_active=True).first()
        return Response({
            'theme': ThemeConfigSerializer(theme).data if theme else {},
            'feature_count': FeatureFlag.objects.count(),
            'enabled_features': FeatureFlag.objects.filter(is_enabled=True).count(),
            'custom_fields': CustomFieldDefinition.objects.filter(is_active=True).count(),
            'widgets': WidgetDefinition.objects.filter(is_active=True).count(),
        })
