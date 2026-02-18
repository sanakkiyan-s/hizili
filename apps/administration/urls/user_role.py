from apps.administration.views import (
    AdminUserCUDAPIViewSet,
    AdminUserDetailViewAPIViewSet,
    CurrentUserRoleInfoAPIViewSet,
    PermissionListAPIViewSet,
    RoleListAPIViewSet,
    UserRoleCUDAPIViewSet,
    UserRoleListAPIViewSet,
)
from apps.common.router import SimpleRouter

router = SimpleRouter()

app_name = "administration"

API_URL_PREFIX = "api/admin/"

router.register(f"{API_URL_PREFIX}user-role/list", UserRoleListAPIViewSet)
router.register(f"{API_URL_PREFIX}role/list", RoleListAPIViewSet)
router.register(f"{API_URL_PREFIX}user-role/cud", UserRoleCUDAPIViewSet)
router.register(f"{API_URL_PREFIX}user/permissions", CurrentUserRoleInfoAPIViewSet)
router.register(f"{API_URL_PREFIX}permissions/list", PermissionListAPIViewSet)
router.register(f"{API_URL_PREFIX}admin-user/cud", AdminUserCUDAPIViewSet)
router.register(f"{API_URL_PREFIX}admin-user/detail", AdminUserDetailViewAPIViewSet)
urlpatterns = [] + router.urls
