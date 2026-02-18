from django.urls import path

from apps.administration.views import KitchenInventoryExportAPIView, KitchenInventoryExportListViewSet
from apps.common.router import AppSimpleRouter

router = AppSimpleRouter()

app_name = "administration"

API_URL_PREFIX = "api/admin/"

router.register(f"{API_URL_PREFIX}kitchen/inventory/export-list", KitchenInventoryExportListViewSet)

urlpatterns = [
    path(f"{API_URL_PREFIX}kitchen/inventory/export", KitchenInventoryExportAPIView.as_view())
] + router.urls
