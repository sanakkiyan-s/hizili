from django_filters import rest_framework as filters

from apps.access.config import UserTypeChoices
from apps.access.models import User
from apps.common.views import AllowAdminOnly, AppModelListAPIViewSet, AppModelRetrieveAPIViewSet
from apps.customer.serializers import CustomerDashboardSerializer, CustomerDetailSerializer, CustomerListSerializer


class CustomerListFilter(filters.FilterSet):
    """Filter Set class Customer Filter"""

    converted = filters.DateFilter(field_name="l2c_converted_on", lookup_expr="date")

    class Meta:
        model = User
        fields = ["l2c_converted_on", "is_active"]


class CustomerListAPIViewSet(AppModelListAPIViewSet):
    """
    API view to list all the customers.
    """

    queryset = User.objects.filter(user_type=UserTypeChoices.customer, is_lead=False).order_by("-l2c_converted_on")
    serializer_class = CustomerListSerializer
    search_fields = ["name", "phone_number"]
    filterset_class = CustomerListFilter

    all_table_columns = {
        "id": "Customer ID",
        "name": "Customer Name",
        "phone_number": "Mobile Number",
        "is_active": "Status",
        "l2c_converted_on": "Joined Date",
    }

    def get_meta_for_table(self) -> dict:
        return {"columns": self.get_table_columns()}


class CustomerDetailAPIViewSet(AppModelRetrieveAPIViewSet):
    """
    API view to retrieve details of a single customer.
    """

    queryset = User.objects.filter(user_type=UserTypeChoices.customer, is_lead=False)
    serializer_class = CustomerDetailSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Customers"


class CustomerDashboardAPIViewSet(AppModelRetrieveAPIViewSet):
    """
    API view set for retrieving customer dashboard data.
    This view set provides functionality to retrieve information related to
    the customer dashboard. It uses the `CustomerDashboardSerializer` for
    serialization and restricts access to users with admin permissions.
    """

    queryset = User.objects.all()
    serializer_class = CustomerDashboardSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Customers"
