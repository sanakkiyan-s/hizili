from django.utils import timezone
from django_filters import rest_framework as filter
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework.permissions import AllowAny

from apps.administration.serializers import BannerListSerializer
from apps.common.views import AppAPIView, AppModelListAPIViewSet, AppModelRetrieveAPIViewSet, NonAuthenticatedAPIMixin
from apps.customer.helpers import get_kitchen_open_status
from apps.inventory.models import Category, Combo, Product
from apps.mobile_api.config import BannerTypeChoices, CardTypeChoices, SectionTypeChoices
from apps.mobile_api.helpers import unauth_get_combos_queryset_mobile_api, unauth_get_products_queryset_mobile_api
from apps.mobile_api.models import AppHomePageBanner
from apps.mobile_api.serializers import (
    AppBannerSerializer,
    ComboDetailSerializer,
    HomePageSerializer,
    UnauthAppCategoryListSerializer,
    UnauthAppComboListSerializer,
    UnauthAppProductListSerializer,
)


class UnauthHomePageAPIView(AppAPIView, NonAuthenticatedAPIMixin):
    """
    API view for home page.
    """

    serializer_class = HomePageSerializer
    permission_classes = [AllowAny]

    @extend_schema(tags=["Home Page"])
    def get(self, request, section_id=None):
        """
        API View for home page
        """

        lat = float(request.query_params.get("latitude"))
        long = float(request.query_params.get("longitude"))
        is_kitchen_online = get_kitchen_open_status(lat=lat, long=long)

        if section_id:
            return self.get_section_by_id(request, section_id, lat, long, is_kitchen_online)
        return self.get_full_home_page(request, lat, long, is_kitchen_online)

    # --------------------------------------------------------- #
    # Method to get full home page with sections
    # --------------------------------------------------------- #
    def get_full_home_page(self, request, lat, long, is_kitchen_online):
        # Fetch Banners, Categories, and Products
        categories = (
            Category.objects.select_related("image").only("id", "identity", "image").active().order_by("position")
        )
        special_menu_items = AppHomePageBanner.objects.filter(type=BannerTypeChoices.today_special_list).first()
        special_menu_items_data = [BannerListSerializer(special_menu_items).data] if special_menu_items else []
        # Fetch products with related BrewMarks, CartItem for the logged-in user
        products = unauth_get_products_queryset_mobile_api(lat=lat, long=long)
        combo = unauth_get_combos_queryset_mobile_api()
        product_list = list(products[:6])
        combo_list = list(combo[:6])
        best_sellers = product_list
        newly_launched = product_list

        # Banner images
        banners = AppHomePageBanner.objects.select_related("image").all()  # Exclude top banner

        # Top banner (excluded from sections)
        top_banner = top_banner = (
            AppHomePageBanner.objects.select_related("image").filter(type=BannerTypeChoices.top_banner).first()
            if is_kitchen_online
            else AppHomePageBanner.objects.select_related("image")
            .filter(type=BannerTypeChoices.kitchen_offline_banner)
            .first()
        )

        # Define sections with their position
        sections = [
            {
                "name": "Categories",
                "type": SectionTypeChoices.category,
                "card_type": "",
                "position": 0,
                "items": special_menu_items_data + UnauthAppCategoryListSerializer(categories, many=True).data,
            },
            {
                "name": "Best Sellers",
                "type": SectionTypeChoices.card,
                "card_type": CardTypeChoices.normal,
                "position": 2,
                "items": UnauthAppProductListSerializer(best_sellers, many=True, context={"request": request}).data,
            },
            {
                "name": "Referral",
                "type": SectionTypeChoices.banner,
                "card_type": "",
                "position": 4,
                "items": AppBannerSerializer(banners.filter(type=BannerTypeChoices.referral)[:1], many=True).data,
            },
            {
                "name": "Newly Launched",
                "type": SectionTypeChoices.card,
                "card_type": CardTypeChoices.small,
                "position": 5,
                "items": UnauthAppProductListSerializer(newly_launched, many=True, context={"request": request}).data,
            },
        ]

        if combo_list:
            sections.append(
                {
                    "name": "Combos",
                    "type": SectionTypeChoices.card,
                    "card_type": CardTypeChoices.large,
                    "position": 3,
                    "items": UnauthAppComboListSerializer(combo_list, many=True, context={"request": request}).data,
                }
            )

        # Sort sections by position dynamically
        sections = sorted(sections, key=lambda x: x["position"])

        response_data = {
            "top_banner": top_banner,
            "sections": sections,  # Ordered sections dynamically
        }

        serializer = self.serializer_class(response_data)
        return self.send_response(serializer.data)

    # --------------------------------------------------------- #
    # New Version of the method to handle section requests by ID
    # --------------------------------------------------------- #
    def get_section_by_id(self, request, section_id, lat, long, is_kitchen_online):
        """
        Handles GET request for a specific home page section by `section_id`.

        Args:
            request: The HTTP request object.
            section_id (str or int): ID of the home page section (1, 2, or 3).

        Returns:
            Response with serialized section data or an error message for invalid ID.
        """

        section_data = {
            "1": self.get_section_one,
            "2": self.get_section_two,
            "3": self.get_section_three,
        }

        handler = section_data.get(str(section_id))
        if not handler:
            return self.send_error_response({"error": "Invalid section ID"})

        response_data = handler(request, lat=lat, long=long, is_kitchen_online=is_kitchen_online)
        serializer = self.serializer_class(response_data, context={"lat": lat, "long": long})
        return self.send_response(serializer.data)

    def get_section_one(self, request, lat, long, is_kitchen_online):
        """
        Returns section 1 data:
            - Top banner
            - Categories (top 8)
            - Special offers banner

        Args:
            request: The HTTP request object.

        Returns:
            Dict with `top_banner` and list of section data.
        """

        categories = (
            Category.objects.select_related("image").only("id", "identity", "image").active().order_by("position")
        )
        top_banner = top_banner = (
            AppHomePageBanner.objects.select_related("image").filter(type=BannerTypeChoices.top_banner).first()
            if is_kitchen_online
            else AppHomePageBanner.objects.select_related("image")
            .filter(type=BannerTypeChoices.kitchen_offline_banner)
            .first()
        )
        special_menu_items = AppHomePageBanner.objects.filter(type=BannerTypeChoices.today_special_list).first()
        special_menu_items_data = [BannerListSerializer(special_menu_items).data] if special_menu_items else []

        return {
            "top_banner": top_banner,
            "sections": [
                {
                    "name": "What's On Your Mind ?",
                    "type": SectionTypeChoices.category,
                    "card_type": "",
                    "position": 0,
                    "items": special_menu_items_data
                    + UnauthAppCategoryListSerializer(categories, many=True, context={"lat": lat, "long": long}).data,
                },
            ],
        }

    def get_section_two(self, request, lat, long, is_kitchen_online):
        """
        Returns section 2 data:
            - Best sellers
            - Top picks

        Args:
            request: The HTTP request object.

        Returns:
            Dict with list of section data including product cards.
        """

        products = unauth_get_products_queryset_mobile_api(lat=lat, long=long)[:6]
        combos = unauth_get_combos_queryset_mobile_api()[:6]
        products_data = UnauthAppProductListSerializer(
            products, many=True, context={"request": request, "lat": lat, "long": long}
        ).data
        combo_data = UnauthAppComboListSerializer(
            combos, many=True, context={"request": request, "lat": lat, "long": long}
        ).data
        sections = [
            {
                "name": "Best Sellers",
                "type": SectionTypeChoices.card,
                "card_type": CardTypeChoices.normal,
                "position": 2,
                "items": products_data,
            }
        ]

        if combo_data:
            sections.append(
                {
                    "name": "Combos",
                    "type": SectionTypeChoices.card,
                    "card_type": CardTypeChoices.large,
                    "position": 3,
                    "items": combo_data,
                }
            )
        return {"sections": sections}

    def get_section_three(self, request, lat, long, is_kitchen_online):
        """
        Returns section 3 data:
            - Referral banner
            - Newly launched products

        Args:
            request: The HTTP request object.

        Returns:
            Dict with list of section data including banners and product cards.
        """

        products = unauth_get_products_queryset_mobile_api(lat=lat, long=long)[:6]
        return {
            "sections": [
                {
                    "name": "Newly Launched",
                    "type": SectionTypeChoices.card,
                    "card_type": CardTypeChoices.small,
                    "position": 5,
                    "items": UnauthAppProductListSerializer(
                        products, many=True, context={"request": request, "lat": lat, "long": long}
                    ).data,
                }
            ]
        }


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
class UnauthAppProductListAPIViewSet(AppModelListAPIViewSet):
    """
    View for listing category details
    """

    queryset = Product.objects.active()  # Default queryset, will be overridden in get_queryset
    serializer_class = UnauthAppProductListSerializer
    search_fields = ["identity"]
    filterset_class = ProductListFilter
    permission_classes = [AllowAny]

    def get_queryset(self):
        """
        Returns a queryset of products with related data for the mobile API.
        """
        lat = float(self.get_request().query_params.get("latitude"))
        long = float(self.get_request().query_params.get("longitude"))
        return unauth_get_products_queryset_mobile_api(lat=lat, long=long)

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


class UnauthComboListFilter(filter.FilterSet):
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
class UnauthAppComboListAPIViewSet(AppModelListAPIViewSet):
    """
    View for listing combo details
    """

    queryset = Combo.objects.active()
    serializer_class = UnauthAppComboListSerializer
    search_fields = ["identity"]
    filterset_class = UnauthComboListFilter
    permission_classes = [AllowAny]

    def get_queryset(self):
        """
        Returns a queryset of combos with related data for the mobile API.
        """

        queryset = unauth_get_combos_queryset_mobile_api()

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


class UnauthComboDetailAPIViewSet(AppModelRetrieveAPIViewSet):
    """
    ComboDetailAPIViewSet is a viewset for retrieving detailed information about active Combo objects.
    """

    queryset = Combo.objects.active()
    serializer_class = ComboDetailSerializer
    permission_classes = [AllowAny]
