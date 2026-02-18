from django_filters import rest_framework as filters

from apps.common.views import AllowAdminOnly, AppModelListAPIViewSet
from apps.order.models import Invoice
from apps.order.serializers import InvoiceListSerializer


class InvoiceListFilter(filters.FilterSet):
    """Filter Set for Invoice List"""

    paid_on = filters.DateFilter(field_name="paid_on", lookup_expr="date")

    class Meta:
        model = Invoice
        fields = ["paid_on"]


class InvoiceListAPIViewSet(AppModelListAPIViewSet):
    """
    Invoice list for admin.
    """

    queryset = Invoice.objects.all().order_by("-created_at")
    serializer_class = InvoiceListSerializer
    search_fields = ["user__name", "user__phone_number", "order__id"]
    filterset_class = InvoiceListFilter
    permission_classes = [AllowAdminOnly]
    feature = "Finance"

    all_table_columns = {
        "user.name": "Customer Name",
        "order.id": "Order ID",
        "paid_amount": "Amount",
        "month": "Month",
        "year": "Year",
        "paid_on": "Paid on",
        "created_at": "Created Date",
        "file": "File",
    }

    def get_meta_for_table(self) -> dict:
        data = {"columns": self.get_table_columns()}
        return data
