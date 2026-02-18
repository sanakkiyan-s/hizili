from apps.common.router import AppSimpleRouter
from apps.customer.views import LocationRequestAPIViewSet, LocationRequestListAPIViewSet

router = AppSimpleRouter()

app_name = "customer"

API_URL_PREFIX = "api/customer/"

router.register(f"{API_URL_PREFIX}request/location", LocationRequestAPIViewSet)
router.register(f"{API_URL_PREFIX}requested-location/list", LocationRequestListAPIViewSet)

urlpatterns = [] + router.urls
