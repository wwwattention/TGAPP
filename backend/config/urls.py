from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from django.views.decorators.csp import csp_override
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from .views import ConfigView, HealthView

handler400 = "config.handlers.bad_request"
handler404 = "config.handlers.not_found"
handler500 = "config.handlers.server_error"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", HealthView.as_view()),
    path("api/config/", ConfigView.as_view()),
    path("api/", include("users.urls")),
    path("api/", include("shop.urls")),
]

if settings.EMULATOR:
    urlpatterns += [path("api/dev/", include("emulator.urls"))]

if settings.DEBUG:
    swagger = SpectacularSwaggerView.as_view(url_name="schema", permission_classes=[])
    urlpatterns += [
        path("api/schema/", SpectacularAPIView.as_view(permission_classes=[]), name="schema"),
        # Swagger loads its scripts from a CDN, the policy of the admin forbids that.
        path("api/docs/", csp_override({})(swagger)),
    ]
