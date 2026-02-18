from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from apps.administration.serializers import DashBoardSerializer, SalesReportSerializer, TopSellingProductSerializer
from apps.common.views import AllowAdminOnly, AppAPIView


class DashBoardAPIView(AppAPIView):
    """
    DashBoardAPIView is a view that handles GET requests for the dashboard data.
    """

    serializer_class = DashBoardSerializer
    permission_classes = [AllowAdminOnly]

    def get(self, request, *args, **kwargs):
        user = self.get_user()
        serializer = self.serializer_class(instance={}, context={"user": user})
        return self.send_response(serializer.data)


class TopSellingProductAPIViewSet(GenericViewSet):
    """
    API view set for retrieving top-selling product data.
    This view set provides two endpoints:
    1. `get`: Retrieves top-selling product data based on a specified period.
    2. `get_meta`: Provides metadata about available periods for querying top-selling products.
    """

    serializer_class = TopSellingProductSerializer
    permission_classes = [AllowAdminOnly]

    @action(detail=False, methods=["get"])
    def get(self, request, *args, **kwargs):
        user = self.request.user
        period = request.query_params.get("period")
        serializer = self.serializer_class(instance={}, context={"user": user, "period": period})
        return Response(serializer.data)

    @action(detail=False, methods=["get"], url_path="meta")
    def get_meta(self, request, *args, **kwargs):
        meta_data = [
            {"id": "last_7_days", "identity": "Last 7 Days"},
            {"id": "previous_month", "identity": "Last Month"},
            {"id": "current_month", "identity": "This Month"},
        ]
        return Response(meta_data)


class SalesReportAPIViewSet(GenericViewSet):
    """
    A view set for handling sales report related API endpoints.
    """

    serializer_class = SalesReportSerializer
    permission_classes = [AllowAdminOnly]

    @action(detail=False, methods=["get"])
    def get(self, request, *args, **kwargs):
        user = self.request.user
        period = request.query_params.get("period")
        serializer = self.serializer_class(instance={}, context={"user": user, "period": period})
        return Response(serializer.data)

    @action(detail=False, methods=["get"], url_path="meta")
    def get_meta(self, request, *args, **kwargs):
        meta_data = [
            {"id": "three_months", "identity": "3 Months"},
            {"id": "six_months", "identity": "6 Months"},
            {"id": "nine_months", "identity": "9 Months"},
            {"id": "twelve_months", "identity": "12 Months"},
        ]
        return Response(meta_data)
