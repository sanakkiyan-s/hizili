from django_filters import rest_framework as filter
from drf_spectacular.utils import extend_schema, extend_schema_view

from apps.common.views import AppModelListAPIViewSet, AppModelRetrieveAPIViewSet
from apps.inventory.models import Combo
from apps.mobile_api.helpers import get_combos_queryset_mobile_api
from apps.mobile_api.serializers import AppComboListSerializer, ComboDetailSerializer


class ComboListFilter(filter.FilterSet):
    """
    FilterSet for filtering Combo objects
    """

    price = filter.CharFilter(method="filter_discounted_price_range")

    def filter_discounted_price_range(self, queryset, name, value):
        if not value:
            return queryset

        matching_ids = []
        for combo in queryset:
            try:
                discounted_price = combo.discounted_price
                if value == "under_50" and discounted_price < 50:
                    matching_ids.append(combo.id)
                elif value == "50_to_150" and 50 <= discounted_price <= 150:
                    matching_ids.append(combo.id)
                elif value == "above_150" and discounted_price > 150:
                    matching_ids.append(combo.id)
            except Exception:
                continue

        return queryset.filter(id__in=matching_ids)

    class Meta:
        model = Combo
        fields = ["num_ratings", "rating", "price"]


@extend_schema_view(
    list=extend_schema(exclude=False),
    retrieve=extend_schema(exclude=True),
    create=extend_schema(exclude=True),
    update=extend_schema(exclude=True),
    partial_update=extend_schema(exclude=True),
    destroy=extend_schema(exclude=True),
    get_meta_for_table_handler=extend_schema(exclude=True),
)
@extend_schema(tags=["Combo"])
class AppComboListAPIViewSet(AppModelListAPIViewSet):
    """
    View for listing combo details
    """

    queryset = Combo.objects.active()
    serializer_class = AppComboListSerializer
    search_fields = ["identity"]
    filterset_class = ComboListFilter

    def get_queryset(self):
        """
        Returns a queryset of combos with related data for the mobile API.
        """
        queryset = get_combos_queryset_mobile_api(self)

        # Handle custom ordering for discounted_price
        ordering = self.request.query_params.get("ordering", "")
        if ordering in ["price", "-price"]:
            # Convert to list and sort by discounted_price property
            combo_list = list(queryset)
            reverse_order = ordering.startswith("-")
            combo_list.sort(key=lambda x: x.discounted_price, reverse=reverse_order)

            # Return queryset ordered by the sorted IDs
            sorted_ids = [combo.id for combo in combo_list]
            queryset = queryset.filter(id__in=sorted_ids)

            # Preserve the order using CASE WHEN
            from django.db.models import Case, IntegerField, When

            preserved_order = Case(
                *[When(id=id, then=pos) for pos, id in enumerate(sorted_ids)], output_field=IntegerField()
            )
            queryset = queryset.annotate(custom_order=preserved_order).order_by("custom_order")

        return queryset

    def get_meta_for_table(self) -> dict:
        """
        Returns metadata for filters used in a table view.
        """
        return {
            "filters": [
                {
                    "name": "Dish Price",
                    "value": {"under_50": "Under 50", "50_to_150": "50 to 150", "above_150": "Above 150"},
                    "key": "discounted_price_range",
                    "type": "select",
                    "position": 0,
                },
                {
                    "name": "Sort By",
                    "value": {
                        "rating": "Rating- Low to High",
                        "-rating": "Rating- High to Low",
                        "price": "Price- Low to High",
                        "-price": "Price- High to Low",
                    },
                    "key": "ordering",
                    "type": "radio",
                    "position": 1,
                },
            ]
        }


class ComboDetailAPIViewSet(AppModelRetrieveAPIViewSet):
    """
    ComboDetailAPIViewSet is a viewset for retrieving detailed information about active Combo objects.
    """

    queryset = Combo.objects.active()
    serializer_class = ComboDetailSerializer
