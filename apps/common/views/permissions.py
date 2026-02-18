from rest_framework.permissions import BasePermission


class RoleBasedPermission(BasePermission):
    """
    Custom permission to check role-based access to features.
    """

    def has_permission(self, request, view):
        from apps.access.config import UserTypeChoices

        if not hasattr(request.user, "user_type") or request.user.user_type != UserTypeChoices.admin:
            return True
        else:
            user_role = request.user.user_role
            if not user_role:
                return False

            feature = getattr(view, "feature", None)

            if not feature:
                return True

            operation_mapping = {"list": "retrieve", "partial_update": "update"}

            operation = view.action if hasattr(view, "action") else "retrieve"
            operation = operation_mapping.get(operation, operation)

            valid_operations = ["create", "retrieve", "update", "delete"]
            if operation not in valid_operations:
                operation = "retrieve"
            return user_role.has_permission(feature, operation)
