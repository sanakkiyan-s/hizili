from apps.common.router import AppSimpleRouter
from apps.customer.views import LeadCreateAPIViewSet, LeadDetailAPIViewSet, LeadListAPIViewSet

app_name = "customer"

API_URL_PREFIX = "api/lead/"

router = AppSimpleRouter()

router.register(f"{API_URL_PREFIX}list", LeadListAPIViewSet)
router.register(f"{API_URL_PREFIX}create", LeadCreateAPIViewSet)
router.register(f"{API_URL_PREFIX}detail", LeadDetailAPIViewSet)

urlpatterns = [] + router.urls
