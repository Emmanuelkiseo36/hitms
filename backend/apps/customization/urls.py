from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    CustomFieldViewSet,
    DashboardLayoutView,
    FeatureFlagViewSet,
    PublicFeaturesView,
    SettingsOverviewView,
    ThemeConfigView,
    WidgetDefinitionViewSet,
)

router = DefaultRouter()
router.register(r'features', FeatureFlagViewSet, basename='feature')
router.register(r'custom-fields', CustomFieldViewSet, basename='custom-field')
router.register(r'widgets', WidgetDefinitionViewSet, basename='widget')

urlpatterns = [
    path('theme/', ThemeConfigView.as_view(), name='theme-config'),
    path('features/enabled/', PublicFeaturesView.as_view(), name='features-enabled'),
    path('layouts/dashboard/', DashboardLayoutView.as_view(), name='dashboard-layout'),
    path('settings/overview/', SettingsOverviewView.as_view(), name='settings-overview'),
    path('', include(router.urls)),
]