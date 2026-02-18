from apps.common.router import AppSimpleRouter
from apps.mobile_api.views import AppCategoryListAPIViewSet

app_name = "mobile_api"

API_URL_PREFIX = "api/"

router = AppSimpleRouter()

router.register(f"{API_URL_PREFIX}category/list", AppCategoryListAPIViewSet)

urlpatterns = [] + router.urls
