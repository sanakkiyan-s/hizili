from drf_spectacular.utils import extend_schema

from apps.administration.serializers import BannerListSerializer
from apps.common.views import AppAPIView
from apps.customer.helpers import get_kitchen_open_status
from apps.inventory.models import Category
from apps.mobile_api.config import BannerTypeChoices, CardTypeChoices, SectionTypeChoices
from apps.mobile_api.helpers import get_combos_queryset_mobile_api, get_products_queryset_mobile_api
from apps.mobile_api.models import AppHomePageBanner
from apps.mobile_api.serializers import (
    AppCategoryListSerializer,
    AppComboListSerializer,
    AppProductListSerializer,
    HomePageSerializer,
)


class HomePageAPIView(AppAPIView):
    """
    API view for home page.
    """

    serializer_class = HomePageSerializer

    @extend_schema(tags=["Home Page"])
    def get(self, request, section_id=None):
        """
        API View for home page
        """

        user = self.get_user()
        is_kitchen_online = get_kitchen_open_status(user)

        if section_id:
            return self.get_section_by_id(request, section_id, is_kitchen_online)
        return self.get_full_home_page(request, is_kitchen_online)

    # --------------------------------------------------------- #
    # Method to get full home page with sections
    # --------------------------------------------------------- #
    def get_full_home_page(self, request, is_kitchen_online):
        # Fetch Banners, Categories, and Products
        categories = (
            Category.objects.select_related("image").only("id", "identity", "image").active().order_by("position")
        )
        special_menu_items = AppHomePageBanner.objects.filter(type=BannerTypeChoices.today_special_list).first()
        special_menu_items_data = [BannerListSerializer(special_menu_items).data] if special_menu_items else []
        # Fetch products with related BrewMarks, CartItem for the logged-in user
        products = get_products_queryset_mobile_api(self)
        combo = get_combos_queryset_mobile_api(self)
        product_list = list(products[:6])
        combo_list = list(combo[:6])
        best_sellers = product_list
        newly_launched = product_list

        # Banner images
        banners = AppHomePageBanner.objects.select_related("image").all()  # Exclude top banner

        # Top banner (excluded from sections)
        top_banner = (
            banners.filter(type=BannerTypeChoices.top_banner).first()
            if is_kitchen_online
            else banners.filter(type=BannerTypeChoices.kitchen_offline_banner).first()
        )
        # Define sections with their position
        sections = [
            {
                "name": "Categories",
                "type": SectionTypeChoices.category,
                "card_type": "",
                "position": 0,
                "items": special_menu_items_data + AppCategoryListSerializer(categories, many=True).data,
            },
            {
                "name": "Best Sellers",
                "type": SectionTypeChoices.card,
                "card_type": CardTypeChoices.normal,
                "position": 2,
                "items": AppProductListSerializer(best_sellers, many=True, context={"request": request}).data,
            },
            {
                "name": "Newly Launched",
                "type": SectionTypeChoices.card,
                "card_type": CardTypeChoices.small,
                "position": 5,
                "items": AppProductListSerializer(newly_launched, many=True, context={"request": request}).data,
            },
        ]

        if combo_list:
            sections.append(
                {
                    "name": "Combos",
                    "type": SectionTypeChoices.card,
                    "card_type": CardTypeChoices.large,
                    "position": 3,
                    "items": AppComboListSerializer(combo_list, many=True, context={"request": request}).data,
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
    def get_section_by_id(self, request, section_id, is_kitchen_online):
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

        response_data = handler(request, is_kitchen_online)
        serializer = self.serializer_class(response_data)
        return self.send_response(serializer.data)

    def get_section_one(self, request, is_kitchen_online):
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
        top_banner = (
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
                    "items": special_menu_items_data + AppCategoryListSerializer(categories, many=True).data,
                },
            ],
        }

    def get_section_two(self, request, is_kitchen_online):
        """
        Returns section 2 data:
            - Best sellers
            - Top picks

        Args:
            request: The HTTP request object.

        Returns:
            Dict with list of section data including product cards.
        """

        products = get_products_queryset_mobile_api(self)[:6]
        combos = get_combos_queryset_mobile_api(self)[:6]
        products_data = AppProductListSerializer(products, many=True, context={"request": request}).data
        combo_data = AppComboListSerializer(combos, many=True, context={"request": request}).data
        sections = []
        if combo_data:
            sections = [
                {
                    "name": "Combos",
                    "type": SectionTypeChoices.card,
                    "card_type": CardTypeChoices.large,
                    "position": 2,
                    "items": combo_data,
                },
                {
                    "name": "Best Sellers",
                    "type": SectionTypeChoices.card,
                    "card_type": CardTypeChoices.normal,
                    "position": 3,
                    "items": products_data,
                },
            ]
        else:
            sections = [
                {
                    "name": "Best Sellers",
                    "type": SectionTypeChoices.card,
                    "card_type": CardTypeChoices.normal,
                    "position": 2,
                    "items": products_data,
                }
            ]
        return {"sections": sections}

    def get_section_three(self, request, is_kitchen_online):
        """
        Returns section 3 data:
            - Referral banner
            - Newly launched products

        Args:
            request: The HTTP request object.

        Returns:
            Dict with list of section data including banners and product cards.
        """

        products = get_products_queryset_mobile_api(self)[:6]
        return {
            "sections": [
                {
                    "name": "Newly Launched",
                    "type": SectionTypeChoices.card,
                    "card_type": CardTypeChoices.small,
                    "position": 5,
                    "items": AppProductListSerializer(products, many=True, context={"request": request}).data,
                },
            ]
        }
