from django_filters import rest_framework as filters

from apps.common.mixins import AdminCustomerActiveQuerysetMixin, LoggingMixin
from apps.common.views import (
    AllowAdminOnly,
    AppModelCUDAPIViewSet,
    AppModelListAPIViewSet,
    AppModelRetrieveAPIViewSet,
    get_upload_api_view,
)
from apps.inventory.models import Category, CategoryImage
from apps.inventory.serializers import BaseCategoryListSerializer, CategoryCUDSerializer, CategoryListSerializer


class CategoryCUDAPIViewSet(LoggingMixin, AppModelCUDAPIViewSet):
    """
    CUD View for Category
    """

    queryset = Category.objects.all()
    serializer_class = CategoryCUDSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Inventory"


class CategoryListFilter(filters.FilterSet):
    is_product_available = filters.BooleanFilter(method="filter_is_product_available")

    class Meta:
        model = Category
        fields = ["is_active", "is_product_available"]

    def filter_is_product_available(self, queryset, name, value):
        if value:
            return queryset.filter(related_products__isnull=False).distinct()
        return queryset.filter(related_products__isnull=True).distinct()


class CommonCategoryListAPIViewSet(AppModelListAPIViewSet):
    """
    Common Api for listing categories (Used as Meta APIs)
    """

    queryset = Category.objects.all().order_by("-created_at")
    serializer_class = BaseCategoryListSerializer
    search_fields = ["identity"]
    filterset_class = CategoryListFilter


class CategoryListAPIViewSet(AppModelListAPIViewSet, AdminCustomerActiveQuerysetMixin):
    """
    View for listing category details
    """

    queryset = Category.objects.all().order_by("-created_at")
    serializer_class = CategoryListSerializer
    search_fields = ["identity"]
    filterset_fields = ["is_active"]

    all_table_columns = {
        "id": "Category ID",
        "identity": "Category Name",
        "product_count": "No. of Products",
        "is_active": "Status",
        "created_at": "Created Date",
    }

    def get_meta_for_table(self) -> dict:
        data = {
            "columns": self.get_table_columns(),
        }
        return data


class CategoryDetailAPIView(AppModelRetrieveAPIViewSet, AdminCustomerActiveQuerysetMixin):
    """
    View for individual category detail information
    """

    queryset = Category.objects.all()
    serializer_class = CategoryListSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Inventory"


CategoryImageUploadAPIView = get_upload_api_view(meta_model=CategoryImage)
