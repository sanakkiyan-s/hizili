from drf_spectacular.utils import extend_schema, extend_schema_view

from apps.common.views import AppModelCreateAPIViewSet, AppModelListAPIViewSet, AppModelRetrieveAPIViewSet
from apps.order.models import Ratings
from apps.order.serializers import RatingsCreateSerializer, RatingsListSerializer


@extend_schema_view(
    list=extend_schema(exclude=True),
    retrieve=extend_schema(exclude=True),
    create=extend_schema(exclude=False),
    update=extend_schema(exclude=True),
    partial_update=extend_schema(exclude=True),
    destroy=extend_schema(exclude=True),
    get_meta_for_create=extend_schema(exclude=True),
    get_meta_for_update=extend_schema(exclude=True),
)
@extend_schema(tags=["Ratings"])
class RatingsCreateAPIViewSet(AppModelCreateAPIViewSet):
    """CUD API ViewSet for Ratings"""

    queryset = Ratings.objects.all()
    serializer_class = RatingsCreateSerializer


@extend_schema_view(
    list=extend_schema(exclude=True),
    retrieve=extend_schema(exclude=False),
    create=extend_schema(exclude=True),
    update=extend_schema(exclude=True),
    partial_update=extend_schema(exclude=True),
    destroy=extend_schema(exclude=True),
    get_meta_for_create=extend_schema(exclude=True),
    get_meta_for_update=extend_schema(exclude=True),
)
@extend_schema(tags=["Ratings"])
class RatingsDetailAPIViewSet(AppModelRetrieveAPIViewSet):
    """Detail API ViewSet for Ratings"""

    queryset = Ratings.objects.all()
    serializer_class = RatingsListSerializer


@extend_schema_view(
    list=extend_schema(exclude=False),
    retrieve=extend_schema(exclude=True),
    create=extend_schema(exclude=True),
    update=extend_schema(exclude=True),
    partial_update=extend_schema(exclude=True),
    destroy=extend_schema(exclude=True),
    get_meta_for_table_handler=extend_schema(exclude=True),
)
@extend_schema(tags=["Ratings"])
class RatingsListAPIViewSet(AppModelListAPIViewSet):
    """List API ViewSet for List Ratings"""

    queryset = Ratings.objects.all()
    serializer_class = RatingsListSerializer
    filterset_fields = ["order"]

    def get_queryset(self):
        return super().get_queryset().filter(customer=self.get_user())
