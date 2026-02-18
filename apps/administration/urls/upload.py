from django.urls import path

from apps.administration.views import KitchenInventoryUploadAPIView, KitchenInventoryUploadListViewSet
from apps.common.router import AppSimpleRouter, SimpleRouter

router = AppSimpleRouter()

app_name = "administration"

API_URL_PREFIX = "api/admin/"

router = SimpleRouter()

router.register(f"{API_URL_PREFIX}kitchen/inventory/upload-list", KitchenInventoryUploadListViewSet)


urlpatterns = [
    path(f"{API_URL_PREFIX}kitchen/inventory/upload", KitchenInventoryUploadAPIView.as_view())
] + router.urls
