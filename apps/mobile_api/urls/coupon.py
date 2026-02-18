from django.urls import path

from apps.common.router import AppSimpleRouter
from apps.mobile_api.views import AppCouponListAPIViewSet, ApplyCouponAPIView, RemoveCouponAPIView

app_name = "mobile_api"

API_URL_PREFIX = "api/coupon/"

router = AppSimpleRouter()

router.register(f"{API_URL_PREFIX}list", AppCouponListAPIViewSet)

urlpatterns = [
    path(f"{API_URL_PREFIX}apply/", ApplyCouponAPIView.as_view()),
    path(f"{API_URL_PREFIX}remove/", RemoveCouponAPIView.as_view()),
] + router.urls
