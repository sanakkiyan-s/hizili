from django.urls import path

from apps.common.router import AppSimpleRouter
from apps.order.views import (
    CouponCUDAPIViewSet,
    CouponDetailAPIViewSet,
    CouponListAPIViewSet,
    CouponThumbnailImageUploadAPIView,
)

app_name = "administration"

router = AppSimpleRouter()

API_URL_PREFIX = "api/admin/coupon/"

router.register(f"{API_URL_PREFIX}cud", CouponCUDAPIViewSet)
router.register(f"{API_URL_PREFIX}list", CouponListAPIViewSet)
router.register(f"{API_URL_PREFIX}detail", CouponDetailAPIViewSet)

urlpatterns = [path(f"{API_URL_PREFIX}thumbnail/upload/", CouponThumbnailImageUploadAPIView.as_view())] + router.urls
