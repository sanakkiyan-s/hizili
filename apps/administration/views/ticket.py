from django_filters import rest_framework as filter
from drf_spectacular.utils import extend_schema

from apps.access.config import UserTypeChoices
from apps.administration.models import Ticket, TicketFile
from apps.administration.serializers import (
    TicketCUDSerializer,
    TicketDashboardSerializer,
    TicketDetailSerializer,
    TicketListSerializer,
)
from apps.common.mixins import LoggingMixin
from apps.common.views import (
    AllowAdminOnly,
    AppAPIView,
    AppModelCUDAPIViewSet,
    AppModelListAPIViewSet,
    AppModelRetrieveAPIViewSet,
    get_upload_api_view,
)


@extend_schema(tags=["Ticket"])
class TicketCUDAPIViewSet(LoggingMixin, AppModelCUDAPIViewSet):
    """
    API viewset for creating, updating, and deleting Ticket instances.
    """

    queryset = Ticket.objects.all()
    serializer_class = TicketCUDSerializer


class TicketListFilter(filter.FilterSet):
    """
    FilterSet for filtering Ticket objects based on recipient, status, creator, and creation date.
    """

    created_at = filter.DateFilter(field_name="created_at", lookup_expr="date")
    created_by = filter.CharFilter(field_name="created_by__user_type", lookup_expr="exact")

    class Meta:
        model = Ticket
        fields = ["recipient", "recipient_type", "status", "created_by", "created_at"]


class TicketListAPIViewSet(AppModelListAPIViewSet):
    """
    A viewset for listing and filtering tickets. It customizes the queryset
    based on the user's type. Admin users can view all tickets, while other
    users can only view tickets where they are the recipient.
    """

    queryset = Ticket.objects.all().order_by("-created_at")
    serializer_class = TicketListSerializer
    search_fields = ["subject"]
    filterset_class = TicketListFilter

    def get_queryset(self):
        user = self.get_user()
        if user.user_type != UserTypeChoices.admin:
            return super().get_queryset().filter(recipient=user)
        return super().get_queryset()

    all_table_columns = {
        "id": "Ticket ID",
        "order_id": "Order ID",
        "subject": "Ticket Subject",
        "assigned_to": "Assigned to",
        "status": "Status",
        "recipient.name": "Recipient",
        "recipient.phone_number": "Mobile Number",
        "created_by": "Created by",
        "created_at": "Created Date & Time",
        "resolved_at": "Resolved Date & Time",
    }

    def get_meta_for_table(self):
        return {"columns": self.get_table_columns()}


class TicketDetailAPIViewSet(AppModelRetrieveAPIViewSet):
    """
    API view set for retrieving detailed information about a ticket.
    """

    queryset = Ticket.objects.all()
    serializer_class = TicketDetailSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Tickets"


class TicketDashboardAPIView(AppAPIView):
    """
    API view for providing ticket-related summary data for the dashboard.
    """

    serializer_class = TicketDashboardSerializer

    def get(self, request, *args, **kwargs):
        """
        Handles GET requests to provide ticket-related summary data.
        """
        serializer = self.serializer_class(instance={}, context={"request": self.request})
        return self.send_response(serializer.data)


TicketFileUploadAPIView = get_upload_api_view(meta_model=TicketFile)
