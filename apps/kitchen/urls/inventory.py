from apps.common.router import AppSimpleRouter
from apps.kitchen.views import KitchenInventoryListAPIViewSet, KitchenInventoryUpdateAPIViewSet

app_name = "kitchen"

API_URL_PREFIX = "api/kitchen/inventory/"

router = AppSimpleRouter()

router.register(f"{API_URL_PREFIX}update", KitchenInventoryUpdateAPIViewSet)
router.register(f"{API_URL_PREFIX}list", KitchenInventoryListAPIViewSet)

urlpatterns = [] + router.urls
