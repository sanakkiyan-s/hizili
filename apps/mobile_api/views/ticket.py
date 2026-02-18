from drf_spectacular.utils import extend_schema, extend_schema_view

from apps.administration.models import Ticket
from apps.common.views import AppModelListAPIViewSet, AppModelRetrieveAPIViewSet
from apps.mobile_api.serializers import AppTicketDetailSerializer, AppTicketListSerializer


@extend_schema_view(
    list=extend_schema(exclude=False),
    retrieve=extend_schema(exclude=True),
    create=extend_schema(exclude=True),
    update=extend_schema(exclude=True),
    partial_update=extend_schema(exclude=True),
    destroy=extend_schema(exclude=True),
    get_meta_for_table_handler=extend_schema(exclude=True),
)
@extend_schema(tags=["Ticket"])
class AppTicketListAPIViewSet(AppModelListAPIViewSet):
    """
    View for listing Ticket details
    """

    queryset = Ticket.objects.all()
    serializer_class = AppTicketListSerializer

    def get_queryset(self):
        return super().get_queryset().filter(recipient=self.get_user()).order_by("-created_at")


@extend_schema_view(
    list=extend_schema(exclude=True),
    retrieve=extend_schema(exclude=False),
    create=extend_schema(exclude=True),
    update=extend_schema(exclude=True),
    partial_update=extend_schema(exclude=True),
    destroy=extend_schema(exclude=True),
)
@extend_schema(tags=["Ticket"])
class AppTicketDetailAPIViewSet(AppModelRetrieveAPIViewSet):
    """
    Mobile API Detail View For Ticket
    """

    queryset = Ticket.objects.all()
    serializer_class = AppTicketDetailSerializer
