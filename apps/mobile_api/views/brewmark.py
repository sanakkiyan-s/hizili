from drf_spectacular.utils import extend_schema, extend_schema_view

from apps.common.views import AppModelListAPIViewSet
from apps.mobile_api.serializers import AppBrewMarkListSerializer


@extend_schema_view(
    list=extend_schema(exclude=False),
    retrieve=extend_schema(exclude=True),
    create=extend_schema(exclude=True),
    update=extend_schema(exclude=True),
    partial_update=extend_schema(exclude=True),
    destroy=extend_schema(exclude=True),
    get_meta_for_create=extend_schema(exclude=True),
    get_meta_for_update=extend_schema(exclude=True),
)
@extend_schema(tags=["Brew Mark"])
class AppBrewMarkListAPIViewSet(AppModelListAPIViewSet):
    """
    API view to handle CRUD operations for BrewMark.
    """

    serializer_class = AppBrewMarkListSerializer

    def get_queryset(self):
        """
        Get the queryset based on the user.
        """
        return self.get_user().related_brewmarks.select_related("product", "combo")
