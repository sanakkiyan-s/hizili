from django_filters import rest_framework as filters

from apps.common.views import (
    AppModelCUDAPIViewSet,
    AppModelListAPIViewSet,
    AppModelRetrieveAPIViewSet,
    AppModelUpdateAPIViewSet,
)
from apps.tealivery.config import TealiveryTypeChoices
from apps.tealivery.models import TealiveryOrder
from apps.tealivery.serializers import (
    TealiveryOrderCUDSerializer,
    TealiveryOrderDetailSerializer,
    TealiveryOrderListSerializer,
    TealiveryOrderStatusUpdateSerializer,
)


class TealiveryOrderCUDAPIViewSet(AppModelCUDAPIViewSet):
    """
    View Set for Tealivery Order CUD
    """

    queryset = TealiveryOrder.objects.all()
    serializer_class = TealiveryOrderCUDSerializer


class TealiveryOrderDetailAPIViewSet(AppModelRetrieveAPIViewSet):
    """Detail API ViewSet for Telivery order"""

    queryset = TealiveryOrder.objects.all()
    serializer_class = TealiveryOrderDetailSerializer


class TealiveryOrderListFilter(filters.FilterSet):
    """Filter class for Tealivery Order"""

    product = filters.NumberFilter(field_name="related_tealivery_order_items__product_id")
    created_at = filters.DateFilter(field_name="created_at", lookup_expr="date")

    class Meta:
        model = TealiveryOrder
        fields = ["type", "created_at", "product", "order_is_opened", "status"]


class TealiveryOrderListAPIViewSet(AppModelListAPIViewSet):
    """View set for Tealivery Order List"""

    queryset = TealiveryOrder.objects.all().order_by("-created_at")
    serializer_class = TealiveryOrderListSerializer
    filterset_class = TealiveryOrderListFilter
    search_fields = ["user__name"]

    subscription_table_columns = {
        "id": "Tealivery ID",
        "user.name": "Customer Name",
        "business_name": "Business Name",
        "frequency": "Frequency",
        "status": "Status",
        "created_at": "Joined Date",
    }

    event_table_columns = {
        "id": "Tealivery ID",
        "user.name": "Customer Name",
        "business_name": "Business Name",
        "category": "Category",
        "order_is_opened": "Status",
        "created_at": "Joined Date",
    }

    def get_meta_for_table(self):
        type = self.request.query_params.get("type", TealiveryTypeChoices.event)
        column = self.event_table_columns if type == TealiveryTypeChoices.event else self.subscription_table_columns

        return {"columns": column}


class TealiveryOrderStatusUpdateAPIViewSet(AppModelUpdateAPIViewSet):
    """ViewSet class For update Tealivery update order status"""

    queryset = TealiveryOrder.objects.all()
    serializer_class = TealiveryOrderStatusUpdateSerializer
