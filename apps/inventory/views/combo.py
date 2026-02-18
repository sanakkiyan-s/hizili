from apps.common.views import (
    AllowAdminOnly,
    AppModelCUDAPIViewSet,
    AppModelListAPIViewSet,
    AppModelRetrieveAPIViewSet,
    get_upload_api_view,
)
from apps.inventory.models import Combo, ComboImage
from apps.inventory.serializers import (
    ComboCUDSerializer,
    ComboDashboardSerializer,
    ComboDetailSerializer,
    ComboListSerializer,
)


class ComboCUDAPIViewSet(AppModelCUDAPIViewSet):
    """API ViweSet for Combo CUD"""

    queryset = Combo.objects.all()
    serializer_class = ComboCUDSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Inventory"


class ComboDetailAPIViewSet(AppModelRetrieveAPIViewSet):
    """API ViewSet For Combo Detail"""

    queryset = Combo.objects.all()
    serializer_class = ComboDetailSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Inventory"


class ComboListAPIViewSet(AppModelListAPIViewSet):
    """API VIewSet for List Combo"""

    queryset = Combo.objects.all().order_by("-created_at")
    serializer_class = ComboListSerializer
    search_fields = ["identity"]
    filterset_fields = ["is_active"]

    all_table_columns = {
        "id": "Combo ID",
        "identity": "Combo Name",
        "no_of_products": "No. of Products",
        "is_active": "Status",
        "created_at": "Created date",
    }

    def get_meta_for_table(self) -> dict:
        return {"columns": self.get_table_columns()}


class ComboDashboardAPIViewSet(AppModelRetrieveAPIViewSet):
    """
    ComboDashboardAPIViewSet is a viewset for retrieving product data for the dashboard.
    """

    queryset = Combo.objects.all()
    serializer_class = ComboDashboardSerializer


ComboImageUploadAPIView = get_upload_api_view(meta_model=ComboImage)
