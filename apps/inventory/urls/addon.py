from django.urls import path
from rest_framework.routers import SimpleRouter

from apps.inventory.views import AddOnCUDAPIViewSet, AddonImageUploadAPIView, AddOnListAPIViewSet

app_name = "inventory"

API_URL_PREFIX = "api/inventory/"

router = SimpleRouter()

router.register(f"{API_URL_PREFIX}addon/list", AddOnListAPIViewSet)
router.register(f"{API_URL_PREFIX}addon/cud", AddOnCUDAPIViewSet)

urlpatterns = [
    path(f"{API_URL_PREFIX}addon/image/upload/", AddonImageUploadAPIView.as_view()),
] + router.urls
