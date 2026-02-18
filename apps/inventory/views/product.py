from apps.common.mixins import AdminCustomerActiveQuerysetMixin
from apps.common.views import (
    AllowAdminOnly,
    AppModelCUDAPIViewSet,
    AppModelDeleteAPIViewSet,
    AppModelListAPIViewSet,
    AppModelRetrieveAPIViewSet,
    get_upload_api_view,
)
from apps.inventory.models import Product, ProductImage, Variant
from apps.inventory.serializers import (
    ProductCUDSerializer,
    ProductDashboardSerializer,
    ProductDetailSerializer,
    ProductListSerializer,
    ProductVariantListSerializer,
    VariantDeleteSerializer,
)
from apps.kitchen.models import Kitchen
from apps.mobile_api.helpers import is_stock_available


class ProductCUDAPIViewSet(AppModelCUDAPIViewSet):
    """CUD View for Product"""

    queryset = Product.objects.all()
    serializer_class = ProductCUDSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Inventory"


class ProductListAPIViewSet(AppModelListAPIViewSet, AdminCustomerActiveQuerysetMixin):
    """View for listing Product details"""

    queryset = Product.objects.all().order_by("-created_at")
    serializer_class = ProductListSerializer
    search_fields = ["identity"]
    filterset_fields = ["is_active", "category"]

    all_table_columns = {
        "id": "Product ID",
        "identity": "Product Name",
        "category.identity": "Category Name",
        "variant_count": "Variants",
        "is_active": "Status",
        "created_at": "Created At",
    }

    def get_meta_for_table(self) -> dict:
        data = {
            "columns": self.get_table_columns(),
        }
        return data


class ProductVariantListAPIViewSet(AppModelListAPIViewSet):
    """View Set class for List product based variants"""

    queryset = Product.objects.all()
    serializer_class = ProductVariantListSerializer
    filterset_fields = ["id"]

    def get_queryset(self):
        kitchen_id = self.request.query_params.get("kitchen")
        kitchen = Kitchen.objects.filter(id=kitchen_id)
        queryset = super().get_queryset()
        if kitchen.exists():
            kitchen_instance = kitchen.first()
            return [
                product
                for product in queryset
                if is_stock_available(product=product, user=self.get_user(), kitchen=kitchen_instance)
            ]
        return queryset

    def get_serializer_context(self):
        """Pass kitchen_id to the serializer context."""

        context = super().get_serializer_context()
        kitchen = Kitchen.objects.filter(id=self.request.query_params.get("kitchen")).first()
        if kitchen:
            context["kitchen"] = kitchen
        return context


class ProductDetailAPIView(AppModelRetrieveAPIViewSet, AdminCustomerActiveQuerysetMixin):
    """View for individual Product detail information"""

    queryset = Product.objects.all()
    serializer_class = ProductDetailSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Inventory"


class VariantDeleteAPIView(AppModelDeleteAPIViewSet):
    """API view for deleting a product variant."""

    queryset = Variant.objects.all()
    serializer_class = VariantDeleteSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Inventory"


class ProductDashboardAPIViewSet(AppModelRetrieveAPIViewSet):
    """
    ProductDashboardAPIViewSet is a viewset for retrieving product data for the dashboard.
    """

    queryset = Product.objects.all()
    serializer_class = ProductDashboardSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Inventory"


ProductImageUploadAPIView = get_upload_api_view(meta_model=ProductImage)
