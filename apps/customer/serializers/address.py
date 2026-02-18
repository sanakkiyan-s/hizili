from rest_framework import serializers

from apps.common.models import COMMON_CHAR_FIELD_MAX_LENGTH
from apps.common.serializers import AppReadOnlyModelSerializer, AppWriteOnlyModelSerializer
from apps.customer.helpers import is_kitchen_available_nearby
from apps.customer.models import AddressBook, UserCurrentLocation


class AddressBookCUDSerializer(AppWriteOnlyModelSerializer):
    """Serializer for AddressBook CUD"""

    user = serializers.HiddenField(default=serializers.CurrentUserDefault())
    receiver_name = serializers.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, required=False)
    is_selected = serializers.BooleanField(default=False, required=False)

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = AddressBook
        fields = [
            "user",
            "latitude",
            "longitude",
            "map_address",
            "name",
            "house_no",
            "building_block",
            "landmark",
            "label",
            "receiver_name",
            "is_selected",
        ]

    def validate_label(self, value):
        """Convert label to lowercase."""

        return value.lower()

    def validate(self, attrs):
        """Validate the fields."""

        user = attrs.get("user")
        label = attrs.get("label")
        latitude = attrs.get("latitude")
        longitude = attrs.get("longitude")
        if not is_kitchen_available_nearby(latitude, longitude):
            raise serializers.ValidationError({"error": "Address is not serviceable."})
        instance = self.instance
        if instance is None:
            attrs["is_selected"] = True
            AddressBook.objects.filter(user=user).update(is_selected=False)
        if AddressBook.objects.filter(user=user, label=label).exclude(id=instance.id if instance else None).exists():
            raise serializers.ValidationError({"error": "This Label is already exists."})
        return attrs


class AddressBookListSerializer(AppReadOnlyModelSerializer):
    """Serializer class for listing addresses"""

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = AddressBook
        fields = [
            "id",
            "user",
            "latitude",
            "longitude",
            "map_address",
            "name",
            "house_no",
            "building_block",
            "landmark",
            "label",
            "receiver_name",
            "created_at",
            "is_selected",
        ]


class UserCurrentLocationSerializer(AppWriteOnlyModelSerializer):
    """Serializer class for user's current location"""

    user = serializers.HiddenField(default=serializers.CurrentUserDefault())
    latitude = serializers.FloatField(required=False, allow_null=True)
    longitude = serializers.FloatField(required=False, allow_null=True)
    address = serializers.PrimaryKeyRelatedField(queryset=AddressBook.objects.all(), required=False, allow_null=True)

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = UserCurrentLocation
        fields = ["user", "latitude", "longitude", "address"]

    def validate(self, attrs):
        """
        Validate the user's current location data.

        - If an address is provided, ensure that it belongs to the authenticated user.
        - If address is valid, remove 'latitude' and 'longitude' from the input.
        - If no address is provided, ensure both 'latitude' and 'longitude' are present.

        Raises:
            serializers.ValidationError: If the address does not belong to the user or
            if latitude/longitude are missing when required.

        Returns:
            dict: The validated and potentially modified attributes.
        """

        user = self.get_user()
        if address := attrs.get("address", None):
            if address.user != user:
                raise serializers.ValidationError({"address": "Address does not belong to the user."})
            attrs.pop("latitude", None)
            attrs.pop("longitude", None)
        else:
            self.validate_fields(attrs=attrs, field_names=["latitude", "longitude"])
        return attrs
