from rest_framework.routers import SimpleRouter

from apps.customer.views import CustomerDashboardAPIViewSet, CustomerDetailAPIViewSet, CustomerListAPIViewSet

app_name = "customer"

API_URL_PREFIX = "api/customer/"

router = SimpleRouter()

router.register(f"{API_URL_PREFIX}list", CustomerListAPIViewSet)
router.register(f"{API_URL_PREFIX}detail", CustomerDetailAPIViewSet)
router.register(f"{API_URL_PREFIX}dashboard", CustomerDashboardAPIViewSet)

urlpatterns = [] + router.urls
