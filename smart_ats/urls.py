from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import serve, static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('accounts.urls')),
    path('', include('jobs.urls')),
    path('', include('applications.urls')),
    path('', include('dashboard.urls')),
    path('api/', include('api.urls')),
]

if settings.DEBUG:
    from drf_yasg.views import get_schema_view
    from drf_yasg import openapi
    from rest_framework import permissions

    schema_view = get_schema_view(
        openapi.Info(
            title="Smart ATS API",
            default_version='v1',
            description="API for Smart ATS - AI-Powered Applicant Tracking System",
        ),
        public=True,
        permission_classes=[permissions.AllowAny],
    )
    urlpatterns += [
        re_path(r'^api/docs/$', schema_view.with_ui('swagger', cache_timeout=0), name='api_docs'),
        re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
    ] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
