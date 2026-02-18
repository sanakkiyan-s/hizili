from apps.administration.models import Ticket
from apps.common.serializers import AppReadOnlyModelSerializer, BaseFileRetrieveSerializer
from apps.mobile_api.serializers import AppOrderListSerializer


class AppTicketListSerializer(AppReadOnlyModelSerializer):
    """
    Serializer for listing ticket details in the mobile API.
    """

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Ticket
        fields = ["id", "status", "subject", "created_at"]


class AppTicketDetailSerializer(AppReadOnlyModelSerializer):
    """
    Serializer for detailed representation of a Ticket object in the mobile API.
    """

    file = BaseFileRetrieveSerializer()
    order = AppOrderListSerializer()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Ticket
        fields = ["id", "subject", "description", "file", "order", "status", "created_at", "resolved_at"]
