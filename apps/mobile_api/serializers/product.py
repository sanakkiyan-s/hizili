from rest_framework import serializers

from apps.common.helpers import get_file_field_url
from apps.common.serializers import AppReadOnlyModelSerializer, BaseFileRetrieveSerializer
from apps.customer.helpers import get_nearest_kitchen
from apps.inventory.models import AddOn, Product, Variant
from apps.mobile_api.helpers import is_stock_available


class AppVariantListSerializer(AppReadOnlyModelSerializer):
    """Serializer class for listing variants"""

    is_in_cart = serializers.SerializerMethodField()
    cart_quantity = serializers.SerializerMethodField()
    price = serializers.FloatField()
    is_stock_available = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Variant
        fields = [
            "id",
            "identity",
            "quantity",
            "unit",
            "offer_price",
            "price",
            "is_in_cart",
            "cart_quantity",
            "is_discount_available",
            "discount",
            "actual_price",
            "is_stock_available",
        ]

    def get_is_in_cart(self, obj) -> bool:
        """
        Return Boolean value based on user cart item for variant
        """

        return bool(getattr(obj, "user_cart_items", []))

    def get_cart_quantity(self, obj) -> int:
        """
        Return quantity if the product is added to cart
        """

        return sum(item.quantity for item in getattr(obj, "user_cart_items", []))

    def get_is_stock_available(self, obj) -> bool:
        """
        Return Boolean value based on stock availability
        """

        kitchen = self.context.get("nearest_kitchen")
        return is_stock_available(obj.product, kitchen=kitchen)


class ProductAddonsListSerializer(AppReadOnlyModelSerializer):
    image = BaseFileRetrieveSerializer()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = AddOn
        fields = ["id", "image", "identity", "price"]


class AppProductListSerializer(AppReadOnlyModelSerializer):
    """Serializer class for listing products"""

    image = serializers.SerializerMethodField()
    variant = serializers.SerializerMethodField()
    is_brewmarked = serializers.SerializerMethodField()
    is_in_cart = serializers.SerializerMethodField()
    cart_quantity = serializers.SerializerMethodField()
    is_stock_available = serializers.SerializerMethodField()
    addons = serializers.SerializerMethodField()
    kitchen_is_open = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Product
        fields = [
            "id",
            "identity",
            "image",
            "is_variant_available",
            "variant",
            "is_brewmarked",
            "is_in_cart",
            "cart_quantity",
            "rating",
            "is_stock_available",
            "num_ratings",
            "type",
            "addons",
            "kitchen_is_open",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._user = self.get_user()
        self._nearest_kitchen = get_nearest_kitchen(self._user)

    def get_variant(self, obj):
        """
        Returns a list of variants for the product.
        """
        return AppVariantListSerializer(
            obj.related_variants.all(),
            many=True,
            context={
                "user": self._user,
                "nearest_kitchen": self._nearest_kitchen,
            },
        ).data

    def get_addons(self, obj):
        """
        Returns a list of addons for the product.
        """
        return ProductAddonsListSerializer(
            obj.addons.all(),
            many=True,
        ).data

    def get_image(self, obj):
        """
        Returns the absolute URL of the image field.
        """

        return get_file_field_url(obj, "image")

    def get_is_brewmarked(self, obj) -> bool:
        """
        Returns whether the product is brewmarked.
        """

        return bool(getattr(obj, "user_brewmarks", []))

    def get_is_in_cart(self, obj) -> bool:
        """
        Return Boolean value based on user cart item for variant
        """

        return bool(getattr(obj, "user_cart_items", []))

    def get_cart_quantity(self, obj) -> int:
        """
        Return quantity if the product is added to cart
        """

        return sum(item.quantity for item in getattr(obj, "user_cart_items", []))

    def get_is_stock_available(self, obj) -> bool:
        """
        Return Boolean value based on stock availability
        """

        return is_stock_available(obj, kitchen=self._nearest_kitchen)

    def get_kitchen_is_open(self, obj):
        """
        Returns whether the nearest kitchen is open.
        """
        if self._nearest_kitchen is not None:
            return getattr(self._nearest_kitchen, "is_open", False)
        return False
