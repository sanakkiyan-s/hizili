from apps.common.views import AppModelCreateAPIViewSet, AppModelListAPIViewSet
from apps.customer.models import LocationRequest
from apps.customer.serializers import LocationRequestCreateSerializer, LocationRequestListSerializer


class LocationRequestAPIViewSet(AppModelCreateAPIViewSet):
    """
    API view set for handling creation of LocationRequest instances.
    """

    queryset = LocationRequest.objects.all()
    serializer_class = LocationRequestCreateSerializer


class LocationRequestListAPIViewSet(AppModelListAPIViewSet):
    """
    APIViewSet for listing LocationRequest objects.
    """

    queryset = LocationRequest.objects.all().order_by("-created_at")
    serializer_class = LocationRequestListSerializer

    all_table_columns = {
        "name": "Name",
        "phone_number": "Phone Number",
        "latitude": "Latitude",
        "longitude": "Longitude",
        "location": "Location",
    }

    def get_meta_for_table(self) -> dict:
        return {"columns": self.get_table_columns()}
