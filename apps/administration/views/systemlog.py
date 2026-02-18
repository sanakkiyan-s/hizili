from django.contrib.contenttypes.models import ContentType
from django.db.models import Q
from django_filters import rest_framework as filters

from apps.access.config import UserTypeChoices
from apps.administration.models import SystemLog, Ticket
from apps.administration.serializers import SystemLogListSerializer
from apps.common.views import AllowAdminOnly, AppModelListAPIViewSet
from apps.order.models import Order


class SystemLogListFilter(filters.FilterSet):
    """
    Filter Class for System Log
    """

    order = filters.CharFilter(method="filter_by_order")
    ticket = filters.CharFilter(method="filter_by_ticket")
    created_at = filters.DateFilter(field_name="created_at", lookup_expr="date")

    class Meta:
        model = SystemLog
        fields = ["type", "content_type", "order", "ticket", "created_at"]

    def filter_by_order(self, queryset, _, value):
        order_content_type = ContentType.objects.get_for_model(Order)
        return queryset.filter(content_type=order_content_type, object_id=int(value))

    def filter_by_ticket(self, queryset, _, value):
        order_content_type = ContentType.objects.get_for_model(Ticket)
        return queryset.filter(content_type=order_content_type, object_id=int(value))


class SystemLogListAPIViewSet(AppModelListAPIViewSet):
    """
    SystemLogListAPIViewSet is a viewset for listing and filtering system logs.
    """

    queryset = SystemLog.objects.all().order_by("-created_at")
    serializer_class = SystemLogListSerializer
    filterset_class = SystemLogListFilter
    permission_classes = [AllowAdminOnly]
    feature = "System Logs"

    def get_queryset(self):
        """
        Returns a queryset of SystemLog objects filtered based on the user's type.
        If the user is of type 'kitchen', the queryset includes:
            - SystemLog entries related to Ticket objects where the user is the recipient.
            - SystemLog entries related to Order objects where the user is the kitchen_user.
        For other user types, the default queryset from the superclass is returned.
        Returns:
            QuerySet: A filtered queryset of SystemLog objects relevant to the user.
        """

        user = self.get_user()

        if user.user_type == UserTypeChoices.kitchen:
            return SystemLog.objects.filter(
                Q(content_type=ContentType.objects.get_for_model(Ticket))
                & Q(object_id__in=Ticket.objects.filter(recipient=user).values_list("id", flat=True))
                | (
                    Q(content_type=ContentType.objects.get_for_model(Order))
                    & Q(object_id__in=Order.objects.filter(kitchen__kitchen_user=user).values_list("id", flat=True))
                )
            )
        return super().get_queryset()
