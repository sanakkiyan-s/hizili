from apps.common.router import AppSimpleRouter
from apps.mobile_api.views import AppBrewMarkListAPIViewSet

app_name = "mobile_api"

API_URL_PREFIX = "api/"

router = AppSimpleRouter()

router.register(f"{API_URL_PREFIX}brewmark/list", AppBrewMarkListAPIViewSet)

urlpatterns = [] + router.urls
