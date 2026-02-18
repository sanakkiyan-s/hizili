from django.db.models import Avg, Q, Sum
from django.utils import timezone
from phonenumber_field.serializerfields import PhoneNumberField
from rest_framework import serializers

from apps.access.config import UserTypeChoices
from apps.access.helpers import KeycloakService
from apps.access.models import User, UserProfilePicture
from apps.access.serializers import BaseUserDetailSerializer
from apps.common.serializers import AppReadOnlyModelSerializer, AppWriteOnlyModelSerializer
from apps.common.validator import (
    validate_gst_number,
    validate_integer_length,
    validate_pan_card_number,
    validate_phone_number,
)
from apps.kitchen.config import KitchenTypeChoices
from apps.kitchen.models import Kitchen


# Base Serializer
class BaseKitchenSerializer(AppReadOnlyModelSerializer):
    """Base serializer class for Kitchen Details"""

    is_active = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Kitchen
        fields = ["id", "identity", "poc_name", "poc_number", "is_active"]

    def get_is_active(self, obj):
        """Get Kitchen User active status"""

        return getattr(obj.kitchen_user, "is_active", False)


# Kitchen CUD
class KitchenUserCUDSerializer(AppWriteOnlyModelSerializer):
    """Serializer class for Kitchen User CUD"""

    phone_number = PhoneNumberField(validators=[validate_phone_number])
    profile_picture = serializers.PrimaryKeyRelatedField(
        queryset=UserProfilePicture.objects.all(), required=False, allow_null=True
    )
    name = serializers.CharField(required=False)

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = User
        fields = ["name", "phone_number", "email", "profile_picture"]

    def validate(self, attrs):
        """Validate that the phone number is unique for create operations only."""

        phone_number = attrs.get("phone_number")
        if self.instance and self.instance.phone_number != phone_number:
            raise serializers.ValidationError({"phone_number": "You Dont have permission to update phone number."})
        return attrs

    def create(self, validated_data):
        """Create a new lead and register the user in Keycloak."""

        try:
            user_token = self.get_request().auth
            # Register the user in Keycloak
            keycloak_id = KeycloakService.create_user(
                user_token=user_token,
                phone_number=str(validated_data["phone_number"]),
                name=validated_data["name"],
                user_type=UserTypeChoices.kitchen,
            )
            user, _ = User.objects.update_or_create(
                keycloak_id=keycloak_id, user_type=UserTypeChoices.kitchen, defaults=validated_data
            )
            return user
        except Exception:
            raise serializers.ValidationError(
                "An error occurred while creating the user. Please try again with a different phone number."
            )

    def update(self, instance, validated_data):
        """
        Updates the given instance with validated data. If the 'name' field in the
        validated data
        is different from the current instance's name, it updates the corresponding
        user in Keycloak
        using the KeycloakService before proceeding with the standard update process.
        """

        if validated_data.get("name", None) == instance.name and validated_data.get("email", None) == instance.email:
            return super().update(instance, validated_data)

        json = {
            "keycloak_id": instance.keycloak_id,
            "firstName": validated_data.get("name", instance.name),
            "email": validated_data.get("email", instance.email),
        }

        KeycloakService.update_user(json=json, auth=self.get_request().auth)
        return super().update(instance, validated_data)


class KitchenCUDSerializer(AppWriteOnlyModelSerializer):
    """Serializer class for Kitchen CUD"""

    poc_number = PhoneNumberField(validators=[validate_phone_number])
    kitchen_type = serializers.ChoiceField(choices=KitchenTypeChoices.values)
    gst_number = serializers.CharField(validators=[validate_gst_number])
    pincode = serializers.IntegerField(validators=[validate_integer_length(6)])
    pan_number = serializers.CharField(validators=[validate_pan_card_number])
    kitchen_user = KitchenUserCUDSerializer()

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = Kitchen
        fields = [
            "identity",
            "kitchen_type",
            "kitchen_user",
            "uengage_store_id",
            "poc_name",
            "poc_number",
            "gst_number",
            "pan_number",
            "address_line1",
            "address_line2",
            "area",
            "pincode",
            "latitude",
            "longitude",
        ]

    def validate_poc_number(self, poc_number):
        """Validate that the phone number is unique for create operations only."""

        if self.instance is None and Kitchen.objects.filter(poc_number=poc_number).exists():
            raise serializers.ValidationError("This poc phone number already exists.")
        return poc_number

    def validate_identity(self, identity):
        """Validate that the identity contains only alphanumeric characters."""

        if not identity.replace(" ", "").isalnum():
            raise serializers.ValidationError("Kitchen Name must contain only alphanumeric characters.")
        return identity

    def create(self, validated_data):
        """Handle creation of Kitchen with nested User data."""

        kitchen_user_data = validated_data.pop("kitchen_user")
        kitchen_user_data["name"] = validated_data.get("identity")
        kitchen_user_serializer = KitchenUserCUDSerializer(data=kitchen_user_data, context=self.context)
        kitchen_user_serializer.is_valid(raise_exception=True)
        kitchen_user_instance = kitchen_user_serializer.save()
        kitchen = Kitchen.objects.create(kitchen_user=kitchen_user_instance, **validated_data)
        return kitchen

    def update(self, instance, validated_data):
        """Handle update of Kitchen with nested User data."""

        kitchen_user_data = validated_data.pop("kitchen_user", None)
        if kitchen_user_data:
            kitchen_user_instance = instance.kitchen_user
            kitchen_user_serializer = KitchenUserCUDSerializer(
                kitchen_user_instance, data=kitchen_user_data, context=self.context, partial=True
            )
            kitchen_user_serializer.is_valid(raise_exception=True)
            kitchen_user_serializer.save()
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


# Kitchen List
class KitchenListSerializer(AppReadOnlyModelSerializer):
    """Serializer class for List the Kitchens"""

    kitchen_user = BaseUserDetailSerializer()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Kitchen
        fields = ["id", "identity", "kitchen_type", "kitchen_user", "is_open", "created_at"]


# Kitchen Detail
class KitchenDetailSerializer(AppReadOnlyModelSerializer):
    """Serializer class for Kitchen Detail"""

    kitchen_user = BaseUserDetailSerializer()

    class Meta(AppReadOnlyModelSerializer):
        model = Kitchen
        fields = [
            "id",
            "identity",
            "kitchen_user",
            "poc_name",
            "poc_number",
            "kitchen_type",
            "gst_number",
            "pan_number",
            "area",
            "pincode",
            "address_line1",
            "address_line2",
            "latitude",
            "longitude",
            "uengage_store_id",
            "is_open",
            "created_at",
        ]


# Kitchen Status Update
class KitchenStatusUpdateSerializer(AppWriteOnlyModelSerializer):
    """
    Serializer for updating the status of a kitchen.
    """

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = Kitchen
        fields = ["is_open"]


# Kitchen Open Status
class KitchenOpenStatusSerializer(AppReadOnlyModelSerializer):
    """
    Serializer for retrieving the open status of a kitchen.
    """

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = Kitchen
        fields = ["is_open"]


# Kitchen Dashboard
class KitchenDashboardSerializer(AppReadOnlyModelSerializer):
    """
    Serializer class for Kitchen Dashboard
    """

    total_sales = serializers.SerializerMethodField()
    avg_orders = serializers.SerializerMethodField()
    avg_quantity = serializers.SerializerMethodField()
    total_products = serializers.SerializerMethodField()
    out_of_stock = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer):
        model = Kitchen
        fields = ["id", "identity", "total_sales", "avg_orders", "avg_quantity", "total_products", "out_of_stock"]

    def get_total_sales(self, obj):
        """
        Calculate total sales for today from the Inventory history table.
        """

        today = timezone.localtime(timezone.now())
        return (
            obj.related_kitcheninventoryhistories.filter(created_at__date=today.date()).aggregate(
                total_sales=Sum("quantity")
            )["total_sales"]
            or 0
        )

    def get_avg_orders(self, obj):
        """
        Calculate average sales for the current month from the Inventory history table.
        """

        current_month = timezone.localtime(timezone.now()).month
        current_year = timezone.localtime(timezone.now()).year
        monthly_sales = obj.related_kitcheninventoryhistories.filter(
            created_at__year=current_year,
            created_at__month=current_month,
        ).aggregate(avg_quantity=Avg("quantity"))
        value = monthly_sales.get("avg_quantity", 0)
        return round(value if value is not None else 0, 2)

    def get_avg_quantity(self, obj):
        """
        Calculate average quantity bought per unique customer from the Inventory history table.
        """

        avg_quantity = (
            obj.related_kitcheninventoryhistories.all()
            .values("user")
            .annotate(total_quantity=Sum("quantity"))
            .aggregate(avg_quantity=Avg("total_quantity"))["avg_quantity"]
        )
        return round(avg_quantity if avg_quantity is not None else 0, 2)

    def get_total_products(self, obj):
        """Calculate the total number of products from the Inventory history table."""
        return obj.related_kitcheninventorys.count()

    def get_out_of_stock(self, obj):
        """
        Calculate the number of out-of-stock products for the kitchen.
        """
        return obj.related_kitcheninventorys.filter(Q(is_available=False) | Q(available_quantity=0)).count()
