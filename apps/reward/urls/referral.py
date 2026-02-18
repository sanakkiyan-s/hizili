from django.urls import path

from apps.common.router import AppSimpleRouter
from apps.reward.view import ReferralCustomerListAPIViewSet, ReferralDashBoardAPIViewSet, ReferralRedirectAppAPIView

router = AppSimpleRouter()

app_name = "reward"

API_URL_PREFIX = "api/referral/"

router.register(f"{API_URL_PREFIX}user/list", ReferralCustomerListAPIViewSet)
router.register(f"{API_URL_PREFIX}dashboard", ReferralDashBoardAPIViewSet)

urlpatterns = [path("invite/<str:code>/", ReferralRedirectAppAPIView.as_view())] + router.urls
