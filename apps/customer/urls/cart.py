from django.urls import path
from rest_framework.routers import SimpleRouter

from apps.customer.views import (
    BaseCartDetailAPIView,
    CartAddRemoveAPIViewSet,
    CartDetailAPIView,
    CheckCartStockAPIView,
)

app_name = "customer"

API_URL_PREFIX = "api/customer/"

router = SimpleRouter()

urlpatterns = [
    path(f"{API_URL_PREFIX}cart/update/", CartAddRemoveAPIViewSet.as_view()),
    path(f"{API_URL_PREFIX}cart/detail/", CartDetailAPIView.as_view()),
    path(f"{API_URL_PREFIX}cart/detail/base/", BaseCartDetailAPIView.as_view()),
    path("api/check/cart/", CheckCartStockAPIView.as_view()),
] + router.urls
