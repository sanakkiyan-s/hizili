from rest_framework.routers import SimpleRouter

from apps.inventory.views import (
    SpecialMenuCUDAPIViewSet,
    SpecialMenuDashboardAPIViewSet,
    SpecialMenuDetailAPIViewSet,
    SpecialMenuListAPIViewSet,
)

app_name = "inventory"

API_URL_PREFIX = "api/inventory/"

router = SimpleRouter()

router.register(f"{API_URL_PREFIX}special-menu/list", SpecialMenuListAPIViewSet)
router.register(f"{API_URL_PREFIX}special-menu/detail", SpecialMenuDetailAPIViewSet)
router.register(f"{API_URL_PREFIX}special-menu/cud", SpecialMenuCUDAPIViewSet)
router.register(f"{API_URL_PREFIX}special-menu/dashboard", SpecialMenuDashboardAPIViewSet)

urlpatterns = [] + router.urls
