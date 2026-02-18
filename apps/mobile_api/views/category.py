from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework.permissions import AllowAny

from apps.common.views import AppModelListAPIViewSet
from apps.inventory.models import Category
from apps.mobile_api.serializers import AppCategoryListSerializer


@extend_schema_view(
    list=extend_schema(exclude=False),
    retrieve=extend_schema(exclude=True),
    create=extend_schema(exclude=True),
    update=extend_schema(exclude=True),
    partial_update=extend_schema(exclude=True),
    destroy=extend_schema(exclude=True),
    get_meta_for_table_handler=extend_schema(exclude=False),
)
@extend_schema(tags=["Category"])
class AppCategoryListAPIViewSet(AppModelListAPIViewSet):
    """
    View for listing category details
    """

    queryset = Category.objects.active().order_by("position")
    serializer_class = AppCategoryListSerializer
    permission_classes = [AllowAny]
    search_fields = ["identity"]
