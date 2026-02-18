from django.urls import path

from apps.common.router import AppSimpleRouter
from apps.order.views import (
    CreateOrderWithoutPaymentAPIView,
    OrderCreateAPIViewSet,
    OrderDetailAPIViewSet,
    OrderListAPIViewSet,
)

app_name = "customer"

API_URL_PREFIX = "api/customer/"

router = AppSimpleRouter()

router.register(f"{API_URL_PREFIX}order/list", OrderListAPIViewSet)
router.register(f"{API_URL_PREFIX}order/detail", OrderDetailAPIViewSet)
router.register(f"{API_URL_PREFIX}order/create", OrderCreateAPIViewSet)

urlpatterns = [path(f"{API_URL_PREFIX}order/free", CreateOrderWithoutPaymentAPIView.as_view())] + router.urls
