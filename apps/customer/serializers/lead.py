from phonenumber_field.serializerfields import PhoneNumberField
from rest_framework import serializers

from apps.access.config import UserTypeChoices
from apps.access.helpers import KeycloakService, generate_referral_code
from apps.access.models import User
from apps.access.serializers import BaseUserDetailSerializer, BaseUserSerializer
from apps.common.serializers import AppWriteOnlyModelSerializer
from apps.common.validator import validate_past_date, validate_phone_number, validate_unique_phone_number


class LeadListSerializer(BaseUserSerializer):
    """Serializer Class for List the leads"""

    class Meta(BaseUserSerializer.Meta):
        model = BaseUserSerializer.Meta.model
        fields = BaseUserSerializer.Meta.fields + ["lead_type", "is_active", "created_at"]


class LeadCreateSerializer(AppWriteOnlyModelSerializer):
    """Serializer Class for create Lead"""

    phone_number = PhoneNumberField(validators=[validate_phone_number])
    email = serializers.EmailField(required=False)
    date_of_birth = serializers.DateField(required=False, validators=[validate_past_date])

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = User
        fields = ["name", "phone_number", "email", "date_of_birth"]

    def validate_phone_number(self, phone_number):
        """Validate that the phone number is unique for create operations."""

        validate_unique_phone_number(User.objects.all(), phone_number, self.instance)
        return phone_number

    def create(self, validated_data):
        """Create a new lead and register the user in Keycloak."""

        try:
            # Register the user in Keycloak
            keycloak_id = KeycloakService.create_user(
                user_token=self.get_request().auth,
                phone_number=str(validated_data["phone_number"]),
                name=validated_data["name"],
                user_type=UserTypeChoices.customer,
            )
            validated_data["referral_code"] = generate_referral_code(validated_data["phone_number"])
            user, _ = User.objects.update_or_create(keycloak_id=keycloak_id, defaults=validated_data)
            return user
        except Exception as e:
            raise serializers.ValidationError(f"Unable to create user: {str(e)}")


class LeadDetailSerializer(BaseUserDetailSerializer):
    """Serializer class for detailed lead information"""

    class Meta(BaseUserDetailSerializer.Meta):
        model = BaseUserDetailSerializer.Meta.model
        fields = BaseUserDetailSerializer.Meta.fields + ["lead_type", "is_active", "created_at"]
