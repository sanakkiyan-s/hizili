from apps.administration.views import SystemLogListAPIViewSet
from apps.common.router import SimpleRouter

router = SimpleRouter()

app_name = "administration"

API_URL_PREFIX = "api/admin/"

router.register(f"{API_URL_PREFIX}logs", SystemLogListAPIViewSet)
urlpatterns = [] + router.urls
