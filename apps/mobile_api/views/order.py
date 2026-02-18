from drf_spectacular.utils import extend_schema, extend_schema_view

from apps.common.views import AppAPIView, AppModelListAPIViewSet, AppModelRetrieveAPIViewSet
from apps.mobile_api.serializers import AppOrderDetailSerializer, AppOrderListSerializer, OrderCancellationSerializer
from apps.order.helpers import cancel_the_order
from apps.order.models import Order


@extend_schema_view(
    list=extend_schema(exclude=False),
    retrieve=extend_schema(exclude=True),
    create=extend_schema(exclude=True),
    update=extend_schema(exclude=True),
    partial_update=extend_schema(exclude=True),
    destroy=extend_schema(exclude=True),
    get_meta_for_table_handler=extend_schema(exclude=True),
)
@extend_schema(tags=["Order"])
class AppOrderListAPIViewSet(AppModelListAPIViewSet):
    """
    App List View for Order List
    """

    queryset = Order.objects.all()
    serializer_class = AppOrderListSerializer

    def get_queryset(self):
        return super().get_queryset().filter(user=self.get_user()).order_by("-created_at")


@extend_schema_view(
    list=extend_schema(exclude=True),
    retrieve=extend_schema(exclude=False),
    create=extend_schema(exclude=True),
    update=extend_schema(exclude=True),
    partial_update=extend_schema(exclude=True),
    destroy=extend_schema(exclude=True),
)
@extend_schema(tags=["Order"])
class AppOrderDetailAPIViewSet(AppModelRetrieveAPIViewSet):
    """
    App Detail View for Order Detail
    """

    queryset = Order.objects.all()
    serializer_class = AppOrderDetailSerializer

    def get_queryset(self):
        return super().get_queryset().filter(user=self.get_user()).order_by("-created_at")


@extend_schema_view(
    list=extend_schema(exclude=True),
    retrieve=extend_schema(exclude=False),
    create=extend_schema(exclude=True),
    update=extend_schema(exclude=True),
    partial_update=extend_schema(exclude=True),
    destroy=extend_schema(exclude=True),
)
@extend_schema(tags=["Order"])
class OrderCancellationAPIView(AppAPIView):
    """
    API View for Order Cancellation
    """

    serializer_class = OrderCancellationSerializer

    def post(self, request, *args, **kwargs):
        """"""

        serializer = self.serializer_class(data=request.data, context={"user": self.get_user()})
        serializer.is_valid(raise_exception=True)
        order = serializer.validated_data.get("order")
        reason = serializer.validated_data.get("reason")

        if order:
            cancel_the_order(order, reason)
            return self.send_response("Order cancelled successfully.")

        self.send_error_response("Something went wrong !")
