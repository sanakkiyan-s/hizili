from django.urls import path

from apps.common.router import AppSimpleRouter
from apps.mobile_api.views import AppOrderDetailAPIViewSet, AppOrderListAPIViewSet, OrderCancellationAPIView

app_name = "mobile_api"

API_URL_PREFIX = "api/"

router = AppSimpleRouter()

router.register(f"{API_URL_PREFIX}order/list", AppOrderListAPIViewSet)
router.register(f"{API_URL_PREFIX}order/detail", AppOrderDetailAPIViewSet)

urlpatterns = [path(f"{API_URL_PREFIX}order/cancel/", OrderCancellationAPIView.as_view())] + router.urls
