from apps.common.router import AppSimpleRouter
from apps.mobile_api.views import AppTicketDetailAPIViewSet, AppTicketListAPIViewSet

app_name = "mobile_api"

API_URL_PREFIX = "api/"

router = AppSimpleRouter()

router.register(f"{API_URL_PREFIX}ticket/list", AppTicketListAPIViewSet)
router.register(f"{API_URL_PREFIX}ticket/detail", AppTicketDetailAPIViewSet)

urlpatterns = [] + router.urls
