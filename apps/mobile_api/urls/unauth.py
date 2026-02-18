from django.urls import path

from apps.common.router import SimpleRouter
from apps.mobile_api.views import (
    UnauthAppComboListAPIViewSet,
    UnauthAppProductListAPIViewSet,
    UnauthComboDetailAPIViewSet,
    UnauthHomePageAPIView,
)

app_name = "mobile_api"
router = SimpleRouter()

API_URL_PREFIX = "api/unauth/"

router.register(f"{API_URL_PREFIX}product/list", UnauthAppProductListAPIViewSet)
router.register(f"{API_URL_PREFIX}combo/list", UnauthAppComboListAPIViewSet, basename="unauth-combo-list")
router.register(f"{API_URL_PREFIX}combo/detail", UnauthComboDetailAPIViewSet)


urlpatterns = [
    path(f"{API_URL_PREFIX}home-page/", UnauthHomePageAPIView.as_view()),
    path(f"{API_URL_PREFIX}home-page/<int:section_id>/", UnauthHomePageAPIView.as_view()),  # noqa E231
] + router.urls
