from django.contrib.auth.models import AnonymousUser
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework.permissions import AllowAny

from apps.access.config import UserTypeChoices
from apps.common.views import AllowCustomerOnly, AppAPIView, AppModelCUDAPIViewSet, AppModelListAPIViewSet
from apps.customer.helpers import check_location_cart_stock, get_existing_address, get_nearest_kitchen
from apps.customer.models import AddressBook, UserCurrentLocation
from apps.customer.serializers import (
    AddressBookCUDSerializer,
    AddressBookListSerializer,
    UserCurrentLocationSerializer,
)


@extend_schema_view(
    list=extend_schema(exclude=True),
    retrieve=extend_schema(exclude=True),
    create=extend_schema(exclude=False),
    update=extend_schema(exclude=False),
    partial_update=extend_schema(exclude=True),
    destroy=extend_schema(exclude=False),
    get_meta_for_create=extend_schema(exclude=True),
    get_meta_for_update=extend_schema(exclude=True),
)
@extend_schema(tags=["Address"])
class AddressBookCUDAPIView(AppModelCUDAPIViewSet):
    """
    API view to handle CRUD operations on address book.
    """

    queryset = AddressBook.objects.all()
    serializer_class = AddressBookCUDSerializer
    permission_classes = [AllowCustomerOnly]

    def get_queryset(self):
        """
        Filter queryset based on user type.
        """

        queryset = super().get_queryset()
        user = self.get_user()
        if user.user_type == UserTypeChoices.customer:
            return queryset.filter(user=user)
        return queryset.none()

    def destroy(self, request, *args, **kwargs):
        """
        Overwrite delete method to return 204 status code if address is deleted successfully.
        """

        instance = self.get_object()
        self.perform_destroy(instance)
        return self.send_response(data="Deleted Successfully")


@extend_schema_view(
    list=extend_schema(exclude=False),
    retrieve=extend_schema(exclude=True),
    create=extend_schema(exclude=True),
    update=extend_schema(exclude=True),
    partial_update=extend_schema(exclude=True),
    destroy=extend_schema(exclude=True),
    get_meta_for_table_handler=extend_schema(exclude=True),
)
@extend_schema(tags=["Address"])
class AddressBookListAPIView(AppModelListAPIViewSet):
    """
    API view to list all the address book entries.
    """

    queryset = AddressBook.objects.all()
    serializer_class = AddressBookListSerializer
    filterset_fields = ["user", "is_selected"]
    search_fields = ["label", "name", "landmark", "building_block", "house_no"]

    def get_queryset(self):
        """
        Filter queryset based on user type.
        """

        queryset = super().get_queryset()
        user = self.get_user()
        if user.user_type == UserTypeChoices.customer:
            return queryset.filter(user=user).order_by("-is_selected", "-created_at")
        elif user.user_type == UserTypeChoices.admin:
            return queryset.order_by("-created_at")
        return queryset.none()

    all_table_columns = {
        "label": "Address Label",
        "created_at": "Created Date",
    }

    def get_meta_for_table(self) -> dict:
        data = {
            "columns": self.get_table_columns(),
        }
        return data


class UserCurrentLocationAPIView(AppAPIView):
    """
    API view to retrieve user's current location.
    """

    serializer_class = UserCurrentLocationSerializer
    permission_classes = [AllowAny]

    @extend_schema(tags=["Address"])
    def post(self, request, *args, **kwargs):
        """
        Retrieve user's current location.
        """

        if isinstance(self.get_request().user, AnonymousUser):
            user = None
        else:
            user = self.get_user()

        address_data = None

        if user:
            existing_location = UserCurrentLocation.objects.filter(user=user).first()
            serializer = self.get_valid_serializer(instance=existing_location)
            data = serializer.validated_data
            latitude = data.get("latitude")
            longitude = data.get("longitude")

            # If address is provided, extract lat and long from it
            address = data.pop("address", None)
            if address:
                data["latitude"] = address.latitude
                data["longitude"] = address.longitude
                AddressBook.objects.filter(user=user).update(is_selected=False)
                address.is_selected = True
                address.save(update_fields=["is_selected"])
                address_data = AddressBookListSerializer(address).data
            elif latitude and longitude:
                # No address — user sent raw lat/lon — so unselect any selected address

                address_check = get_existing_address(user=user, latitude=latitude, longitude=longitude)
                if address_check:
                    data["latitude"] = address_check.latitude
                    data["longitude"] = address_check.longitude
                    AddressBook.objects.filter(user=user).update(is_selected=False)
                    address_check.is_selected = True
                    address_check.save(update_fields=["is_selected"])
                    address_data = AddressBookListSerializer(address_check).data
                else:
                    AddressBook.objects.filter(user=user, is_selected=True).update(is_selected=False)

            serializer.save(**data)
            kitchen = get_nearest_kitchen(user, lat=data["latitude"], long=data["longitude"])
            check_location_cart_stock(user)
        else:
            latitude = self.get_request().data.get("latitude")
            longitude = self.get_request().data.get("longitude")
            kitchen = get_nearest_kitchen(user=None, lat=latitude, long=longitude)

        if not kitchen:
            return self.send_response({"is_service_available": False, "address": address_data, "kitchen": None})
        return self.send_response({"is_service_available": True, "address": address_data, "kitchen": kitchen.identity})


class ValidateUserCurrentLocationAPIView(AppAPIView):
    """Validate user current location."""

    permission_classes = [AllowAny]

    @extend_schema(tags=["Address"])
    def get(self, request, *args, **kwargs):
        """Return Current location is servable or not."""

        if isinstance(self.get_request().user, AnonymousUser):
            lat = self.get_request().query_params.get("latitude")
            long = self.get_request().query_params.get("longitude")
            user = None
        else:
            user = self.get_user()
        kitchen = (
            get_nearest_kitchen(user) if user else get_nearest_kitchen(user=None, lat=float(lat), long=float(long))
        )
        if not kitchen:
            return self.send_response({"is_service_available": False})
        return self.send_response({"is_service_available": True})
