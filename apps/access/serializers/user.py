from rest_framework import serializers

from apps.access.helpers import KeycloakService
from apps.access.models import User, UserProfilePicture
from apps.common.serializers import AppWriteOnlyModelSerializer
from apps.common.validations import validate_past_date


class UserProfileUpdateSerializer(AppWriteOnlyModelSerializer):
    """Base Serializer class for Update User Profile"""

    email = serializers.EmailField(required=False)
    name = serializers.CharField(required=False)
    date_of_birth = serializers.DateField(required=False, validators=[validate_past_date], allow_null=True)
    profile_picture = serializers.PrimaryKeyRelatedField(
        queryset=UserProfilePicture.objects.all(), required=False, allow_null=True
    )

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = User
        fields = ["email", "profile_picture", "name", "date_of_birth"]

    def validate_name(self, name):
        """Validate that the identity contains only alphanumeric characters."""

        if not name.replace(" ", "").isalnum():
            raise serializers.ValidationError("Name must contain only alphanumeric characters or spaces.")
        return name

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
