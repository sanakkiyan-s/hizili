from apps.common.router import AppSimpleRouter
from apps.reward.view import CoinLedgerListAPIViewSet

router = AppSimpleRouter()

app_name = "reward"

API_URL_PREFIX = "api/coin/"

router.register(f"{API_URL_PREFIX}user/list", CoinLedgerListAPIViewSet)

urlpatterns = [] + router.urls
