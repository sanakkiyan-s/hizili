from rest_framework import serializers

from apps.common.serializers import AppReadOnlyModelSerializer, BaseFileRetrieveSerializer
from apps.customer.helpers import get_kitchen_open_status
from apps.inventory.models import Combo
from apps.mobile_api.helpers import is_stock_available


class AppComboListSerializer(AppReadOnlyModelSerializer):
    """
    Serializer for listing combo details available in the app.
    """

    image = BaseFileRetrieveSerializer()
    is_in_cart = serializers.SerializerMethodField()
    cart_quantity = serializers.SerializerMethodField()
    is_stock_available = serializers.SerializerMethodField()
    is_brewmarked = serializers.SerializerMethodField()
    kitchen_is_open = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Combo
        fields = [
            "id",
            "identity",
            "image",
            "combo_detail",
            "discount_type",
            "discount_value",
            "total_price",
            "is_brewmarked",
            "discounted_price",
            "is_in_cart",
            "cart_quantity",
            "is_stock_available",
            "rating",
            "num_ratings",
            "type",
            "kitchen_is_open",
        ]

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

        combo_items = obj.related_comboitems.all()
        return all(is_stock_available(item.product, user=self.get_user()) for item in combo_items)

    def get_kitchen_is_open(self, obj) -> bool:
        """
        Determines whether the kitchen is currently open for the user.
        """

        return get_kitchen_open_status(user=self.get_user())


class ComboDetailSerializer(AppReadOnlyModelSerializer):
    """
    Serializer for Combo model that provides detailed information about a combo.
    """

    description = serializers.SerializerMethodField()
    image = BaseFileRetrieveSerializer()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Combo
        fields = [
            "id",
            "identity",
            "image",
            "description",
            "discounted_price",
            "discount_type",
            "total_price",
            "discount_value",
            "rating",
            "type",
        ]

    def get_description(self, obj) -> str:
        combo_items = obj.related_comboitems.all()

        description_parts = []
        for item in combo_items:
            description_parts.append(f"{item.quantity} {item.product.identity}")
        return ", ".join(description_parts)
