from django.urls import path
from rest_framework.routers import SimpleRouter

from apps.inventory.views import (
    ComboCUDAPIViewSet,
    ComboDashboardAPIViewSet,
    ComboDetailAPIViewSet,
    ComboImageUploadAPIView,
    ComboListAPIViewSet,
)

app_name = "inventory"

API_URL_PREFIX = "api/inventory/"

router = SimpleRouter()

router.register(f"{API_URL_PREFIX}combo/list", ComboListAPIViewSet)
router.register(f"{API_URL_PREFIX}combo/detail", ComboDetailAPIViewSet)
router.register(f"{API_URL_PREFIX}combo/cud", ComboCUDAPIViewSet)
router.register(f"{API_URL_PREFIX}combo/dashboard", ComboDashboardAPIViewSet)

urlpatterns = [
    path(f"{API_URL_PREFIX}combo/image/upload/", ComboImageUploadAPIView.as_view()),
] + router.urls
