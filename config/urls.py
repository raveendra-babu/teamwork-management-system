from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView


def health_check(request):
    return JsonResponse(
        {
            'status': 'ok',
            'service': 'Nexgile – FactoryIQ Manufacturing Excellence Portal API',
            'version': '1.0.0',
        }
    )


urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/health/', health_check, name='api-health'),
    # OpenAPI schema & interactive docs
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    # Versioned REST API routes for all 9 FactoryIQ apps
    path('api/v1/accounts/', include('accounts.urls')),
    path('api/v1/projects/', include('projects.urls')),
    path('api/v1/production/', include('production.urls')),
    path('api/v1/quality/', include('quality.urls')),
    path('api/v1/supply-chain/', include('supply_chain.urls')),
    path('api/v1/after-sales/', include('after_sales.urls')),
    path('api/v1/documents/', include('documents.urls')),
    path('api/v1/analytics/', include('analytics.urls')),
    path('api/v1/notifications/', include('notifications.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
