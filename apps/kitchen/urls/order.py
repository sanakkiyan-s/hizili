from apps.common.router import SimpleRouter
from apps.kitchen.views import KitchenOrderStatusUpdateAPIViewSet

app_name = "kitchen"

API_URL_PREFIX = "api/kitchen/"

router = SimpleRouter()

router.register(f"{API_URL_PREFIX}order/status/update", KitchenOrderStatusUpdateAPIViewSet)

urlpatterns = [] + router.urls
