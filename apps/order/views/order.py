from django_filters import rest_framework as filters

from apps.access.config import UserTypeChoices
from apps.common.views import (
    AllowAdminOnly,
    AppAPIView,
    AppModelCreateAPIViewSet,
    AppModelListAPIViewSet,
    AppModelRetrieveAPIViewSet,
)
from apps.order.config import OrderStatusChoices
from apps.order.helpers import create_order_from_cart
from apps.order.models import Order
from apps.order.serializers import OrderCreateSerializer, OrderDetailSerializer, OrderListSerializer


class OrderListFilter(filters.FilterSet):
    """Filter set class for Order List"""

    created_at = filters.DateFilter(field_name="created_at", lookup_expr="date")
    status = filters.CharFilter(method="filter_by_status")
    type = filters.CharFilter(method="filter_for_today_and_past")
    kitchen_user = filters.NumberFilter(field_name="kitchen__kitchen_user")

    class Meta:
        model = Order
        fields = ["status", "order_status", "created_at", "user", "kitchen", "coupon", "kitchen_user"]

    def filter_by_status(self, queryset, name, value):
        """Custom method to filter the status based on value"""

        if value == "cancelled":
            return queryset.filter(order_status__in=[OrderStatusChoices.cancelled, OrderStatusChoices.payment_failed])
        elif value == "completed":
            return queryset.filter(order_status=OrderStatusChoices.delivered)
        else:
            return queryset.exclude(
                order_status__in=[
                    OrderStatusChoices.delivered,
                    OrderStatusChoices.cancelled,
                    OrderStatusChoices.payment_failed,
                ]
            )

    def filter_for_today_and_past(self, queryset, name, value):
        """Custom method to filter the past and today order"""

        if value == "today":
            return queryset.exclude(
                order_status__in=[
                    OrderStatusChoices.delivered,
                    OrderStatusChoices.cancelled,
                    OrderStatusChoices.payment_failed,
                ]
            )
        else:
            return queryset.filter(
                order_status__in=[
                    OrderStatusChoices.delivered,
                    OrderStatusChoices.cancelled,
                    OrderStatusChoices.payment_failed,
                ]
            )


class OrderListAPIViewSet(AppModelListAPIViewSet):
    """
    API view to list all the orders.
    """

    queryset = Order.objects.all().order_by("-created_at")
    serializer_class = OrderListSerializer
    filterset_class = OrderListFilter
    search_fields = ["user__name", "user__phone_number"]

    def get_queryset(self):
        """
        Filter queryset based on user type.
        """

        queryset = super().get_queryset()
        user = self.get_user()
        if user.user_type == UserTypeChoices.admin:
            return queryset
        elif user.user_type == UserTypeChoices.kitchen:
            return queryset.filter(kitchen=user.related_kitchens.first())
        return queryset.filter(user=user)

    all_table_columns = {
        "id": "Order ID",
        "user.name": "Customer Name",
        "total_price": "Total Bill",
        "order_status": "Status",
        "created_at": "Order Date & Time",
    }

    def get_meta_for_table(self) -> dict:
        data = {
            "columns": self.get_table_columns(),
        }
        return data


class OrderDetailAPIViewSet(AppModelRetrieveAPIViewSet):
    """
    API view to retrieve details of a single order.
    """

    queryset = Order.objects.all()
    serializer_class = OrderDetailSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Orders"

    def get_queryset(self):
        if self.get_user().user_type == UserTypeChoices.kitchen:
            return super().get_queryset().filter(kitchen__kitchen_user=self.get_user())
        return super().get_queryset()


class OrderCreateAPIViewSet(AppModelCreateAPIViewSet):
    """Create API View set for create Order"""

    queryset = Order.objects.all()
    serializer_class = OrderCreateSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Orders"


class CreateOrderWithoutPaymentAPIView(AppAPIView):
    """Create Order Without Payment"""

    def post(self, request, *args, **kwargs):
        """
        Handle POST request to create an order without payment.
        """

        user = self.get_user()
        cart = user.related_carts.all()

        if not cart.exists() or any(item.payable_amount > 0 for item in cart):
            return self.send_error_response("Invalid request")

        order = create_order_from_cart(user)
        return self.send_response(data={"order_id": order.id}, message="Order created successfully.")
