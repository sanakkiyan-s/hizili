from django.urls import path

from apps.common.router import AppSimpleRouter
from apps.mobile_api.views import ApplyCoinAPIView, CoinDetailListAPIViewSet, RemoveAppliedCoinAPIView

app_name = "mobile_api"

API_URL_PREFIX = "api/"

router = AppSimpleRouter()

router.register(f"{API_URL_PREFIX}coin/transaction", CoinDetailListAPIViewSet)

urlpatterns = [
    path(f"{API_URL_PREFIX}coin/apply/", ApplyCoinAPIView.as_view()),
    path(f"{API_URL_PREFIX}coin/remove/", RemoveAppliedCoinAPIView.as_view()),
] + router.urls
