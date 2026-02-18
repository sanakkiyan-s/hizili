from django.shortcuts import get_object_or_404
from django_filters import rest_framework as filters

from apps.access.config import UserTypeChoices
from apps.common.views import (
    AllowAdminOnly,
    AppAPIView,
    AppModelCUDAPIViewSet,
    AppModelListAPIViewSet,
    AppModelRetrieveAPIViewSet,
    get_upload_api_view,
)
from apps.kitchen.models import Kitchen, KitchenImage
from apps.kitchen.serializers import (
    KitchenCUDSerializer,
    KitchenDashboardSerializer,
    KitchenDetailSerializer,
    KitchenListSerializer,
    KitchenOpenStatusSerializer,
    KitchenStatusUpdateSerializer,
)


class KitchenFilter(filters.FilterSet):
    """Filter class for Join Date in Kitchen"""

    created_at = filters.DateFilter(field_name="created_at", lookup_expr="date")
    is_active = filters.BooleanFilter(field_name="kitchen_user__is_active")

    class Meta:
        model = Kitchen
        fields = ["created_at", "is_active"]


class KitchenCUDAPIViewSet(AppModelCUDAPIViewSet):
    """
    View Set for kitchen CUD
    """

    queryset = Kitchen.objects.all()
    serializer_class = KitchenCUDSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Kitchens"


class KitchenListAPIViewSet(AppModelListAPIViewSet):
    """
    View Set for list kitchens
    """

    queryset = Kitchen.objects.all().order_by("-created_at")
    serializer_class = KitchenListSerializer
    permission_classes = [AllowAdminOnly]
    search_fields = ["identity"]
    filterset_class = KitchenFilter

    all_table_columns = {
        "id": "Kitchen ID",
        "identity": "Kitchen Name",
        "kitchen_user__phone_number": "Mobile number",
        "kitchen_type": "Kitchen type",
        "is_open": "Open Status",
        "kitchen_user__is_active": "Status",
        "created_at": "Created Date",
    }

    def get_meta_for_table(self) -> dict:
        return {"columns": self.get_table_columns()}


class KitchenDetailAPIViewSet(AppModelRetrieveAPIViewSet):
    """An API ViewSet for Kitchen Detail"""

    queryset = Kitchen.objects.all()
    serializer_class = KitchenDetailSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Kitchens"


class KitchenStatusUpdateAPIView(AppAPIView):
    """
     API view that allows updating the open status of a kitchen.
    Methods:
        patch(request):
            Handles partial updates to the kitchen status.
            It retrieves the kitchen instance associated with the current user,
            validates the input data using the serializer, saves the updated status,
            and returns a response containing the updated data.
    """

    serializer_class = KitchenStatusUpdateSerializer

    def patch(self, request):
        """Handle partial update for Kitchen status"""

        instance = Kitchen.objects.filter(kitchen_user=self.get_user()).first()
        serializer = self.get_valid_serializer(instance=instance)
        serializer.save()
        return self.send_response(serializer.data)


class KitchenOpenStatusAPIView(AppAPIView):
    """
    API view to retrieve the open status of a kitchen.

    This view allows authenticated users of type 'kitchen' to check the current
    open status (online/offline) of their associated kitchen. If the user is not
    a kitchen user, an authorization error is returned.
    """

    serializer_class = KitchenOpenStatusSerializer

    def get(self, request):
        """
        Handle GET request to retrieve the open status of the authenticated user's kitchen.
        """

        user = self.get_user()
        if user.user_type == UserTypeChoices.kitchen:
            kitchen = get_object_or_404(Kitchen, kitchen_user=user)
            serializer = self.serializer_class(kitchen)
            return self.send_response(serializer.data)
        return self.send_response("User is not authorized to access kitchen.", status_code=403)


class KitchenProfileDetailAPIView(AppAPIView):
    """
    A view that handles retrieving kitchen profile details
    for authenticated users of type 'kitchen'.
    """

    serializer_class = KitchenDetailSerializer

    def get(self, request):
        """
        Handle GET request to retrieve kitchen profile details for the authenticated kitchen user.

        Returns:
            Response: Serialized kitchen profile details if the user is of type 'kitchen'.
        """

        user = self.get_user()
        if user.user_type == UserTypeChoices.kitchen:
            kitchen = get_object_or_404(Kitchen, kitchen_user=user)
            serializer = self.serializer_class(kitchen)
            return self.send_response(serializer.data)
        return self.send_response("User is not authorized to access kitchen profile details.", status_code=403)


class KitchenDashboardAPIViewSet(AppModelRetrieveAPIViewSet):
    """
    KitchenDashboardAPIViewSet is a viewset for retrieving product data for the dashboard.
    """

    queryset = Kitchen.objects.all()
    serializer_class = KitchenDashboardSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Kitchens"


KitchenImageUploadAPIView = get_upload_api_view(meta_model=KitchenImage)
