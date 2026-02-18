from django_filters import rest_framework as filters

from apps.access.config import UserTypeChoices
from apps.common.views import AllowAdminOnly, AppModelListAPIViewSet, AppModelUpdateAPIViewSet
from apps.kitchen.models import KitchenInventory
from apps.kitchen.serializers import KitchenInventoryCUDSerializer, KitchenInventoryListSerializer


class KitchenInventoryFilter(filters.FilterSet):
    """Class for filtering Kitchen Inventory"""

    category = filters.CharFilter(field_name="product__category")

    class Meta:
        model = KitchenInventory
        fields = ["product__category"]


class KitchenInventoryListAPIViewSet(AppModelListAPIViewSet):
    """ViewSet class for List Kitchen Inventory"""

    def get_queryset(self):
        if self.get_user().user_type == UserTypeChoices.kitchen:
            return KitchenInventory.objects.filter(kitchen__kitchen_user=self.get_user()).order_by("-created_at")
        kitchen_id = self.request.query_params.get("kitchen")
        return KitchenInventory.objects.filter(kitchen_id=kitchen_id).order_by("-created_at")

    serializer_class = KitchenInventoryListSerializer
    search_fields = ["product"]
    filterset_class = KitchenInventoryFilter


class KitchenInventoryUpdateAPIViewSet(AppModelUpdateAPIViewSet):
    """API ViewSet for Kitchen Inventory"""

    queryset = KitchenInventory.objects.all()
    serializer_class = KitchenInventoryCUDSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Kitchens"
