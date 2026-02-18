from apps.common.router import SimpleRouter
from apps.order.views import RatingsCreateAPIViewSet, RatingsListAPIViewSet

router = SimpleRouter()

app_name = "customer"
API_PREFIX_URL = "api/customer/"

router.register(f"{API_PREFIX_URL}ratings/create", RatingsCreateAPIViewSet)
router.register(f"{API_PREFIX_URL}ratings/list", RatingsListAPIViewSet)

urlpatterns = [] + router.urls
