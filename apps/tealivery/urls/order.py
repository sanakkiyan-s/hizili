from apps.common.router import SimpleRouter
from apps.tealivery.views import (
    TealiveryOrderCUDAPIViewSet,
    TealiveryOrderDetailAPIViewSet,
    TealiveryOrderListAPIViewSet,
    TealiveryOrderStatusUpdateAPIViewSet,
)

router = SimpleRouter()

app_name = "tealivery"

API_URL_PREFIX = "api/tealivery/"

router.register(f"{API_URL_PREFIX}order/cud", TealiveryOrderCUDAPIViewSet)
router.register(f"{API_URL_PREFIX}order/detail", TealiveryOrderDetailAPIViewSet)
router.register(f"{API_URL_PREFIX}order-list", TealiveryOrderListAPIViewSet)
router.register(f"{API_URL_PREFIX}order/status/update", TealiveryOrderStatusUpdateAPIViewSet)

urlpatterns = [] + router.urls
