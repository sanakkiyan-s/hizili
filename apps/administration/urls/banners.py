from django.urls import path

from apps.administration.views import (
    BannerDetailAPIViewSet,
    BannerImageUploadAPIView,
    BannerListAPIViewSet,
    BannerUpdateAPIViewSet,
)
from apps.common.router import SimpleRouter

router = SimpleRouter()

app_name = "administration"

API_URL_PREFIX = "api/admin/"

router.register(f"{API_URL_PREFIX}banner/list", BannerListAPIViewSet)
router.register(f"{API_URL_PREFIX}banner/update", BannerUpdateAPIViewSet)
router.register(f"{API_URL_PREFIX}banner/detail", BannerDetailAPIViewSet)
urlpatterns = [path(f"{API_URL_PREFIX}banner/image/", BannerImageUploadAPIView.as_view())] + router.urls
