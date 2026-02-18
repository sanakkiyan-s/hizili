from rest_framework.decorators import action

from apps.access.config import UserTypeChoices
from apps.access.models import Permission, User, UserRole
from apps.access.serializers import BaseUserDetailSerializer
from apps.administration.serializers import (
    AdminUserCUDSerializer,
    PermissionListSerializer,
    RolesListSerializer,
    UserRoleCUDSerializer,
    UserRolesListSerializer,
)
from apps.common.views import AllowAdminOnly, AppModelCUDAPIViewSet, AppModelListAPIViewSet, AppModelRetrieveAPIViewSet


class UserRoleListAPIViewSet(AppModelListAPIViewSet):
    """
    UserRoleListAPIViewSer is a viewset for listing and filtering user roles.
    """

    queryset = User.objects.filter(user_type=UserTypeChoices.admin)
    serializer_class = UserRolesListSerializer
    filterset_fields = ["is_active"]
    search_fields = ["phone_number", "name"]
    permission_classes = [AllowAdminOnly]
    feature = "Roles & Permissions"

    all_table_columns = {
        "name": "User Name",
        "role": "Role",
        "phone_number": "Mobile Number",
        "email": "Email",
        "is_active": "Status",
        "created_at": "Created Date",
    }

    def get_meta_for_table(self) -> dict:
        return {"columns": self.get_table_columns()}


class RoleListAPIViewSet(AppModelListAPIViewSet):
    """
    UserRoleListAPIViewSer is a viewset for listing and filtering user roles.
    """

    queryset = UserRole.objects.active()
    serializer_class = RolesListSerializer
    filterset_fields = ["is_active"]
    search_fields = ["identity"]
    permission_classes = [AllowAdminOnly]
    feature = "Roles & Permissions"

    all_table_columns = {
        "identity": "Role Name",
        "users": "Users",
        "is_active": "Status",
        "created_at": "Created Date",
    }

    def get_meta_for_table(self) -> dict:
        return {"columns": self.get_table_columns()}


class UserRoleCUDAPIViewSet(AppModelCUDAPIViewSet):
    """View for User Role CUD"""

    serializer_class = UserRoleCUDSerializer
    queryset = UserRole.objects.all()

    @action(
        methods=["GET"],
        detail=True,
        url_path="permissions",
    )
    def permissions(self, request, pk=None):
        user_role = self.get_object()
        permissions = self.serializer_class().get_all_permissions(user_role)
        return self.send_response(permissions)


class PermissionListAPIViewSet(AppModelListAPIViewSet):
    """View for Current User Role Permission List"""

    serializer_class = PermissionListSerializer
    queryset = Permission.objects.all()
    permission_classes = [AllowAdminOnly]
    feature = "Roles & Permissions"


class CurrentUserRoleInfoAPIViewSet(AppModelListAPIViewSet):
    """View for Current User Role Permission List"""

    serializer_class = PermissionListSerializer
    queryset = Permission.objects.all()

    def get_queryset(self):
        """Filter based on Current Role of user"""

        return super().get_queryset().filter(user_role=self.get_user().user_role)


class AdminUserCUDAPIViewSet(AppModelCUDAPIViewSet):
    queryset = User.objects.all()
    serializer_class = AdminUserCUDSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Roles & Permissions"


class AdminUserDetailViewAPIViewSet(AppModelRetrieveAPIViewSet):
    queryset = User.objects.all()
    serializer_class = BaseUserDetailSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Roles & Permissions"
