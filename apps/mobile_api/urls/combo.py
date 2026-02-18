from apps.common.router import AppSimpleRouter
from apps.mobile_api.views import AppComboListAPIViewSet, ComboDetailAPIViewSet

app_name = "mobile_api"

API_URL_PREFIX = "api/"

router = AppSimpleRouter()

router.register(f"{API_URL_PREFIX}combo/list", AppComboListAPIViewSet)
router.register(f"{API_URL_PREFIX}combo/detail", ComboDetailAPIViewSet)

urlpatterns = [] + router.urls
