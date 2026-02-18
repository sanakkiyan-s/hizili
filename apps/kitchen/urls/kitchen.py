from django.urls import path

from apps.common.router import AppSimpleRouter
from apps.kitchen.views import (
    KitchenCUDAPIViewSet,
    KitchenDashboardAPIViewSet,
    KitchenDetailAPIViewSet,
    KitchenImageUploadAPIView,
    KitchenListAPIViewSet,
    KitchenOpenStatusAPIView,
    KitchenProfileDetailAPIView,
    KitchenStatusUpdateAPIView,
)

app_name = "kitchen"

API_URL_PREFIX = "api/kitchen/"

router = AppSimpleRouter()

router.register(f"{API_URL_PREFIX}cud", KitchenCUDAPIViewSet)
router.register(f"{API_URL_PREFIX}list", KitchenListAPIViewSet)
router.register(f"{API_URL_PREFIX}detail", KitchenDetailAPIViewSet)
router.register(f"{API_URL_PREFIX}dashboard", KitchenDashboardAPIViewSet)

urlpatterns = [
    path(f"{API_URL_PREFIX}image/upload/", KitchenImageUploadAPIView.as_view()),
    path(f"{API_URL_PREFIX}update/status/", KitchenStatusUpdateAPIView.as_view()),
    path(f"{API_URL_PREFIX}open/status/", KitchenOpenStatusAPIView.as_view()),
    path(f"{API_URL_PREFIX}profile/", KitchenProfileDetailAPIView.as_view()),
] + router.urls
