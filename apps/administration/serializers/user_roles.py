from rest_framework import serializers

from apps.access.config import UserTypeChoices
from apps.access.helpers import KeycloakService
from apps.access.models import Feature, Permission, User, UserRole
from apps.common.serializers import AppReadOnlyModelSerializer, AppWriteOnlyModelSerializer, BaseIdentitySerializer
from apps.customer.serializers import LeadCreateSerializer


class PermissionListSerializer(AppReadOnlyModelSerializer):
    """Serializer to list permissions"""

    feature = BaseIdentitySerializer()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Permission
        fields = [
            "id",
            "uuid",
            "feature",
            "create",
            "update",
            "retrieve",
            "delete",
        ]


class UserRoleCUDSerializer(AppWriteOnlyModelSerializer):
    """Serializer for UserRole CUD"""

    role_permissions = serializers.ListField(write_only=True)
    description = serializers.CharField(allow_blank=True, required=False)

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = UserRole
        fields = ["identity", "description", "role_permissions"]

    def to_representation(self, instance):
        """Update User Role Permissions"""

        representation = super().to_representation(instance)
        representation["role_permissions"] = self.get_all_permissions(instance)
        return representation

    def create(self, validated_data):
        """Create User Roles and Permissions"""

        role_permissions = validated_data.pop("role_permissions", [])
        user_role_instance, _ = UserRole.objects.get_or_create(identity=validated_data.get("identity"))
        user_role_instance.description = validated_data.get("description", "")

        for permissions in role_permissions:
            permission = permissions.pop("permissions")
            feature = Feature.objects.get_or_none(id=permissions.pop("feature"))
            permissions_data = {"user_role": user_role_instance, "feature": feature, **permission}
            Permission.objects.create(**permissions_data)

        return user_role_instance

    def update(self, instance, validated_data):
        """Update User Roles and Permissions"""

        instance.identity = validated_data.get("identity", instance.identity)
        instance.description = validated_data.get("description", instance.description)
        instance.save()
        permissions_data = validated_data.pop("role_permissions", [])
        for permission in permissions_data:
            permissions = permission.pop("permissions")
            feature_data = permission.pop("feature")
            feature = Feature.objects.filter(id=feature_data).first()
            if not feature:
                raise serializers.ValidationError({"message": "Not a valid feature"})

            Permission.objects.update_or_create(feature=feature, user_role=instance, defaults=permissions)

        return instance

    def get_meta(self) -> dict:
        """Meta for CUD API."""

        return {
            "feature": self.serialize_for_meta(queryset=Feature.objects.all(), fields=["id", "identity"]),
            "user_role": self.serialize_for_meta(queryset=UserRole.objects.all(), fields=["id", "identity"]),
        }

    def get_all_permissions(self, instance):
        """To get all permission of a particular UserRole"""

        permissions_list = []

        for feature in Feature.objects.all():
            permission = Permission.objects.get_or_none(feature=feature, user_role=instance)

            if permission:
                permissions_list.append(
                    {
                        "feature": {
                            "identity": feature.identity,
                            "id": feature.id,
                        },
                        "create": permission.create,
                        "update": permission.update,
                        "retrieve": permission.retrieve,
                        "delete": permission.delete,
                    }
                )

        return {
            "id": instance.id,
            "uuid": instance.uuid,
            "identity": instance.identity,
            "description": instance.description,
            "permissions": permissions_list,
        }


class UserRolesListSerializer(AppReadOnlyModelSerializer):
    """
    UserRolesListSerializer is a serializer class that
    used to serialize user role data for read-only purposes.
    """

    role = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = User
        fields = ["id", "name", "role", "phone_number", "email", "is_active", "created_at"]

    def get_role(self, obj):
        """Get the identity of the user role."""
        return obj.user_role.identity if obj.user_role else None


class RolesListSerializer(AppReadOnlyModelSerializer):
    """
    UserRolesListSerializer is a serializer class that
    used to serialize user role data for read-only purposes.
    """

    users = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = UserRole
        fields = ["id", "identity", "users", "is_active", "created_at"]

    def get_users(self, obj):
        """Get the count of users in this role."""
        return User.objects.filter(user_role=obj).count()


class AdminUserCUDSerializer(LeadCreateSerializer):
    user_role = serializers.PrimaryKeyRelatedField(queryset=UserRole.objects.all())

    class Meta(LeadCreateSerializer.Meta):
        model = LeadCreateSerializer.Meta.model
        fields = LeadCreateSerializer.Meta.fields + ["user_role"]

    def create(self, validated_data):
        """Create a new lead and register the user in Keycloak."""

        try:
            # Register the user in Keycloak
            keycloak_id = KeycloakService.create_user(
                user_token=self.get_request().auth,
                phone_number=str(validated_data["phone_number"]),
                name=validated_data["name"],
                user_type=UserTypeChoices.admin,
            )
            user, _ = User.objects.update_or_create(
                keycloak_id=keycloak_id, user_type=UserTypeChoices.admin, defaults=validated_data
            )
            return user
        except Exception as e:
            raise serializers.ValidationError(f"Unable to create user: {str(e)}")

    def update(self, instance, validated_data):
        """
        Updates the user instance and synchronizes the changes with the Keycloak backend.
        """

        json = {
            "keycloak_id": instance.keycloak_id,
            "firstName": validated_data.get("name", instance.name),
            "email": validated_data.get("email", instance.email),
        }

        KeycloakService.update_user(json=json, auth=self.get_request().auth)

        return super().update(instance, validated_data)
