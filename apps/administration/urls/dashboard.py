from django.urls import path

from apps.administration.views import DashBoardAPIView, SalesReportAPIViewSet, TopSellingProductAPIViewSet
from apps.common.router import AppSimpleRouter

app_name = "administration"

API_URL_PREFIX = "api/dashboard/"

router = AppSimpleRouter()

router.register(f"{API_URL_PREFIX}top-selling-product", TopSellingProductAPIViewSet)
router.register(f"{API_URL_PREFIX}sales-report", SalesReportAPIViewSet)

urlpatterns = [path(f"{API_URL_PREFIX}dashboard", DashBoardAPIView.as_view())] + router.urls
