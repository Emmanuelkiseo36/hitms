from django.contrib import admin
from django.urls import include, path, re_path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from django.conf import settings

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/', include('apps.core.urls')),
    path('api/v1/', include('apps.accounts.urls')),
    path('api/v1/', include('apps.organization.urls')),
    path('api/v1/', include('apps.devices.urls')),
    path('api/v1/', include('apps.audit.urls')),
    path('api/v1/', include('apps.customization.urls')),
    path('api/v1/', include('apps.monitoring.urls')),
    path('api/v1/', include('apps.alerts.urls')),
    path('api/v1/', include('apps.maintenance.urls')),
    path('api/v1/', include('apps.discovery.urls')),
    path('api/v1/', include('apps.reports.urls')),
    path('api/v1/', include('apps.analytics.urls')),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]

if getattr(settings, 'SERVE_SPA', False):
    from apps.core.spa_views import serve_spa_asset, serve_spa_index

    urlpatterns += [
        re_path(r'^assets/(?P<path>.*)$', serve_spa_asset),
        path('', serve_spa_index),
        re_path(r'^(?!api/|admin/|static/|media/).+$', serve_spa_index),
    ]
