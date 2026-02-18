from django.utils import timezone
from django_filters import rest_framework as filter
from drf_spectacular.utils import extend_schema, extend_schema_view

from apps.common.views import AppModelListAPIViewSet
from apps.inventory.models import Product
from apps.mobile_api.helpers import get_products_queryset_mobile_api
from apps.mobile_api.serializers import AppProductListSerializer


class ProductListFilter(filter.FilterSet):
    """
    FilterSet for filtering Product objects based on
        - Price: low_to_high, high_to_low
        - Dish Price: under_50, 50_to_150, above_150
    """

    today_special = filter.BooleanFilter(method="filter_today_special")
    price = filter.CharFilter(method="filter_dish_price_range")
    ordering = filter.OrderingFilter(
        fields={"min_price": "price", "-min_price": "-price", "rating": "rating", "-rating": "-rating"},
        field_labels={
            "min_price": "Price",
        },
    )

    def filter_dish_price_range(self, queryset, name, value):
        if value == "under_50":
            return queryset.filter(related_variants__price__lt=50).distinct()
        elif value == "50_to_150":
            return queryset.filter(related_variants__price__gte=50, related_variants__price__lte=150).distinct()
        elif value == "above_150":
            return queryset.filter(related_variants__price__gt=150).distinct()
        return queryset

    def filter_today_special(self, queryset, name, value):
        if value:
            today = timezone.localtime(timezone.now()).date()
            return queryset.filter(
                related_specialmenus__menu_date__menu_date=today, related_specialmenus__menu_date__is_active=True
            ).distinct()
        return queryset

    class Meta:
        model = Product
        fields = ["category", "rating", "price", "ordering", "type", "today_special"]


@extend_schema_view(
    list=extend_schema(exclude=False),
    retrieve=extend_schema(exclude=True),
    create=extend_schema(exclude=True),
    update=extend_schema(exclude=True),
    partial_update=extend_schema(exclude=True),
    destroy=extend_schema(exclude=True),
    get_meta_for_table_handler=extend_schema(exclude=True),
)
@extend_schema(tags=["Product"])
class AppProductListAPIViewSet(AppModelListAPIViewSet):
    """
    View for listing category details
    """

    queryset = Product.objects.active()  # Default queryset, will be overridden in get_queryset
    serializer_class = AppProductListSerializer
    search_fields = ["identity"]
    filterset_class = ProductListFilter

    def get_queryset(self):
        """
        Returns a queryset of products with related data for the mobile API.
        """
        return get_products_queryset_mobile_api(self)

    def get_meta_for_table(self) -> dict:
        """
        Returns metadata for filters used in a table view.

        This metadata includes filter options for dish price ranges and sorting by price.
        Each filter is defined with:
            - name: Display name of the filter
            - value: A dictionary of filter values and their corresponding labels
            - key: The query parameter key used in the API
            - type: Type of filter UI element (e.g., select, radio)
            - position: Order in which the filter should appear in the UI

        Returns:
            dict: A dictionary containing a list of filter definitions under the "filters" key.
        """
        return {
            "filters": [
                {
                    "name": "Dish Price",
                    "value": {"under_50": "Under 50", "50_to_150": "50 to 150", "above_150": "Above 150"},
                    "key": "price",
                    "type": "select",
                    "position": 0,
                },
                {
                    "name": "Sort By",
                    "value": {
                        "price": "Price- Low to High",
                        "-price": "Price- High to Low",
                        "rating": "Rating- Low to High",
                        "-rating": "Rating- High to Low",
                    },
                    "key": "ordering",
                    "type": "radio",
                    "position": 1,
                },
            ]
        }
