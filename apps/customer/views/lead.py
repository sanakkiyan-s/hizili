from django_filters import rest_framework as filters

from apps.access.config import UserTypeChoices
from apps.access.models import User
from apps.common.views import (
    AllowAdminOnly,
    AppModelCreateAPIViewSet,
    AppModelListAPIViewSet,
    AppModelRetrieveAPIViewSet,
)
from apps.customer.serializers import LeadCreateSerializer, LeadDetailSerializer, LeadListSerializer


class LeadListFilter(filters.FilterSet):
    """Filter class for Lead Listing"""

    joined = filters.DateFilter(field_name="created_at", lookup_expr="date")

    class Meta:
        model = User
        fields = ["created_at"]


class LeadListAPIViewSet(AppModelListAPIViewSet):
    """ViewSet for listing Leads"""

    queryset = User.objects.filter(user_type=UserTypeChoices.customer, is_lead=True).order_by("-created_at")
    serializer_class = LeadListSerializer
    search_fields = ["name", "phone_number"]
    filterset_class = LeadListFilter

    all_table_columns = {
        "id": "Lead ID",
        "name": "Lead Name",
        "lead_type": "Lead Type",
        "phone_number": "Mobile Number",
        "is_active": "Status",
        "created_at": "Create Date",
    }

    def get_meta_for_table(self) -> dict:
        return {"columns": self.get_table_columns()}


class LeadCreateAPIViewSet(AppModelCreateAPIViewSet):
    """ViewSet class for create lead"""

    queryset = User.objects.all()
    serializer_class = LeadCreateSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Customers"


class LeadDetailAPIViewSet(AppModelRetrieveAPIViewSet):
    """ViewSet class for retrieve lead"""

    queryset = User.objects.filter(user_type=UserTypeChoices.customer, is_lead=True)
    serializer_class = LeadDetailSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Customers"
