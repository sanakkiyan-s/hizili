from django.db.models import Case, When
from django.utils import timezone

from apps.common.views import AllowAdminOnly, AppModelCUDAPIViewSet, AppModelListAPIViewSet, AppModelRetrieveAPIViewSet
from apps.inventory.models import SpecialMenu, SpecialMenuDate
from apps.inventory.serializers import (
    SpecialMenuCUDSerializer,
    SpecialMenuDashboardSerializer,
    SpecialMenuDetailSerializer,
    SpecialMenuListSerializer,
)


class SpecialMenuCUDAPIViewSet(AppModelCUDAPIViewSet):
    """
    API view set for creating SpecialMenu instances.
    """

    queryset = SpecialMenuDate.objects.all()
    serializer_class = SpecialMenuCUDSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Inventory"


class SpecialMenuListAPIViewSet(AppModelListAPIViewSet):
    """
    API view set for listing and retrieving special menu dates.
    """

    queryset = SpecialMenuDate.objects.all()
    serializer_class = SpecialMenuListSerializer
    filterset_fields = ["menu_date", "is_active"]
    permission_classes = [AllowAdminOnly]
    feature = "Inventory"

    def get_search_fields(self, view, request):
        """
        Override to allow searching by the 'day_name' property (computed field).
        """
        return ["day_name"]

    all_table_columns = {
        "menu_date": "Listed Date & Day",
        "product_count": "No. of Products",
        "is_active": "Status",
        "created_at": "Created date",
    }

    def get_meta_for_table(self) -> dict:
        return {"columns": self.get_table_columns()}

    def get_queryset(self):
        queryset = super().get_queryset()
        today = timezone.localtime(timezone.now()).date()
        try:
            queryset = queryset.annotate(
                is_past=Case(
                    When(menu_date__lt=today, then=1),  # Past dates
                    default=0,  # Today and future dates
                )
            ).order_by("is_past", "menu_date")
            return queryset
        except Exception:
            return queryset


class SpecialMenuDetailAPIViewSet(AppModelListAPIViewSet):
    """
    SpecialMenuDetailAPIViewSet is a viewset for handling API requests related to the SpecialMenu model.
    """

    queryset = SpecialMenu.objects.all()
    serializer_class = SpecialMenuDetailSerializer
    filterset_fields = ["menu_date"]
    permission_classes = [AllowAdminOnly]
    feature = "Inventory"


class SpecialMenuDashboardAPIViewSet(AppModelRetrieveAPIViewSet):
    """
    ProductDashboardAPIViewSet is a viewset for retrieving product data for the dashboard.
    """

    queryset = SpecialMenuDate.objects.all()
    serializer_class = SpecialMenuDashboardSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Inventory"
