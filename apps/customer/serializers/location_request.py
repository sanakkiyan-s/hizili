from geopy.distance import geodesic
from geopy.geocoders import Nominatim
from rest_framework import serializers

from apps.common.serializers import AppReadOnlyModelSerializer, AppWriteOnlyModelSerializer
from apps.customer.models import LocationRequest


class LocationRequestCreateSerializer(AppWriteOnlyModelSerializer):
    user = serializers.HiddenField(default=serializers.CurrentUserDefault())

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = LocationRequest
        fields = ["user", "latitude", "longitude"]

    def validate(self, attrs):
        user = attrs.get("user")
        lat = attrs.get("latitude")
        long = attrs.get("longitude")

        # Check if user already requested a location nearby (within 100 meters)

        existing_requests = LocationRequest.objects.filter(user=user)
        for req in existing_requests:
            prev_location = (req.latitude, req.longitude)
            new_location = (lat, long)
            distance = geodesic(prev_location, new_location).meters
            if distance < 100:
                raise serializers.ValidationError(
                    {"error": "You have already requested this address or a nearby location. We're working on it..."}
                )

        return attrs

    def create(self, validated_data):
        """
        Creates a new instance using the validated data, performs reverse geocoding to obtain address information
        from latitude and longitude, and adds the address to the validated data before saving.
        """

        lat = validated_data.get("latitude")
        long = validated_data.get("longitude")
        geolocator = Nominatim(user_agent="geoapi")
        location = geolocator.reverse((lat, long))
        validated_data["address"] = location.raw if location else None
        return super().create(validated_data)


class LocationRequestListSerializer(AppReadOnlyModelSerializer):
    """
    Serializer for listing LocationRequest objects with additional computed fields.
    """

    name = serializers.SerializerMethodField()
    phone_number = serializers.SerializerMethodField()
    location = serializers.SerializerMethodField()
    latitude = serializers.SerializerMethodField()
    longitude = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = LocationRequest
        fields = ["name", "phone_number", "latitude", "longitude", "location"]

        latitude = serializers.SerializerMethodField()
        longitude = serializers.SerializerMethodField()

    def get_latitude(self, obj):
        return round(obj.latitude, 6) if obj.latitude is not None else None

    def get_longitude(self, obj):
        return round(obj.longitude, 6) if obj.longitude is not None else None

    def get_name(self, obj):
        """
        Retrieves the name of the user associated with the given object.
        """

        return getattr(obj.user, "name", None)

    def get_phone_number(self, obj):
        phone = getattr(getattr(obj, "user", None), "phone_number", None)
        return str(phone) if phone else ""

    def get_location(self, obj):
        """
        Retrieves the geographical area information for the given object's latitude and longitude.
        """

        if obj.address:
            if isinstance(obj.address, dict):
                return obj.address.get("display_name")
            try:
                import json

                address_dict = json.loads(obj.address)
                return address_dict.get("display_name")
            except Exception:
                pass
        return None
