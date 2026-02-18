"""
URL configuration for hizli-backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularSwaggerView

from apps.common.swagger import CachedMobileSchemaView

urlpatterns = [
    path(settings.ADMIN_URL, admin.site.urls),
    path("api/schema/", CachedMobileSchemaView.as_view(), name="schema-mobile"),
    path("api/schema/swagger-ui/", SpectacularSwaggerView.as_view(url_name="schema-mobile"), name="swagger-ui-mobile"),
    path("", include("apps.access.urls")),
    path("", include("apps.inventory.urls")),
    path("", include("apps.customer.urls")),
    path("", include("apps.kitchen.urls")),
    path("", include("apps.order.urls")),
    path("", include("apps.administration.urls")),
    path("", include("apps.mobile_api.urls")),
    path("", include("apps.tealivery.urls")),
    path("", include("apps.uengage.urls")),
    path("", include("apps.reward.urls")),
    path("", include("apps.notification.urls")),
    path("", include("apps.common.urls")),
]

# Static & Media Files
# ------------------------------------------------------------------------------
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
