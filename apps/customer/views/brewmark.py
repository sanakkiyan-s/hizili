from drf_spectacular.utils import extend_schema, extend_schema_view

from apps.common.views import AppAPIView, AppModelCreateAPIViewSet, AppModelListAPIViewSet
from apps.customer.config import CartItemTypeChoice
from apps.customer.models import BrewMark
from apps.customer.serializers import BrewMarkCUDSerializer, BrewMarkListSerializer


@extend_schema_view(
    list=extend_schema(exclude=True),
    retrieve=extend_schema(exclude=True),
    create=extend_schema(exclude=False),
    update=extend_schema(exclude=True),
    partial_update=extend_schema(exclude=True),
    destroy=extend_schema(exclude=False),
    get_meta_for_create=extend_schema(exclude=True),
    get_meta_for_update=extend_schema(exclude=True),
)
@extend_schema(tags=["Brew Mark"])
class BrewMarkCreateAPIViewSet(AppModelCreateAPIViewSet):
    """
    API view to handle CRUD operations for BrewMark.
    """

    queryset = BrewMark.objects.all()
    serializer_class = BrewMarkCUDSerializer


@extend_schema_view(
    list=extend_schema(exclude=False),
    retrieve=extend_schema(exclude=True),
    create=extend_schema(exclude=True),
    update=extend_schema(exclude=True),
    partial_update=extend_schema(exclude=True),
    destroy=extend_schema(exclude=True),
    get_meta_for_table_handler=extend_schema(exclude=True),
)
@extend_schema(tags=["Brew Mark"])
class BrewMarkListAPIViewSet(AppModelListAPIViewSet):
    """
    API view to list all the BrewMark entries.
    """

    queryset = BrewMark.objects.all()
    serializer_class = BrewMarkListSerializer
    filterset_fields = ["user"]

    all_table_columns = {
        "product.identity": "Product Name",
        "product.category": "Category",
    }

    def get_meta_for_table(self) -> dict:
        return {"columns": self.get_table_columns()}


@extend_schema_view(
    list=extend_schema(exclude=False),
    retrieve=extend_schema(exclude=True),
    create=extend_schema(exclude=True),
    update=extend_schema(exclude=True),
    partial_update=extend_schema(exclude=True),
    destroy=extend_schema(exclude=True),
    get_meta_for_table_handler=extend_schema(exclude=True),
)
@extend_schema(tags=["Brew Mark"])
class BrewMarkDeleteAPIView(AppAPIView):
    """
    API view to handle the deletion of a BrewMark entry.
    """

    def post(self, request, *args, **kwargs):
        type = request.data.get("type")
        product = request.data.get("product")
        combo = request.data.get("combo")

        if not product and not combo:
            return self.response_bad_request("Product is required.")

        user = self.get_user()
        brewmark = (
            BrewMark.objects.get_or_none(user=user, product=product)
            if type == CartItemTypeChoice.product
            else BrewMark.objects.get_or_none(user=user, combo=combo)
        )
        if brewmark:
            brewmark.delete()
            return self.send_response("BrewMark deleted successfully.")
        else:
            return self.send_error_response("BrewMark not found.")
