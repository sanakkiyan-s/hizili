from rest_framework import serializers

from apps.common.helpers import get_file_field_url
from apps.common.serializers import AppReadOnlyModelSerializer
from apps.common.utils import estimate_delivery_time
from apps.customer.config import CartItemTypeChoice
from apps.inventory.models import AddOn, Combo, Product, Variant
from apps.order.models import Order, OrderItem, Ratings


class OrderVariantSerializer(AppReadOnlyModelSerializer):
    """Serializer for cart variants"""

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Variant
        fields = ["id", "identity", "quantity", "unit"]


class OrderProductSerializer(AppReadOnlyModelSerializer):
    """Serializer for cart products"""

    image = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Product
        fields = ["id", "identity", "image"]

    def get_image(self, obj):
        """
        Returns the absolute URL of the image field.
        """

        return get_file_field_url(obj, "image")


class OrderComboSerializer(AppReadOnlyModelSerializer):
    """Serializer for cart Combo"""

    image = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Combo
        fields = ["id", "identity", "image"]

    def get_image(self, obj):
        """
        Returns the absolute URL of the image field.
        """

        return get_file_field_url(obj, "image")


class AppOrderListSerializer(AppReadOnlyModelSerializer):
    """
    Serializer class for App Order List
    """

    products = serializers.SerializerMethodField()
    combo = serializers.SerializerMethodField()
    is_rated = serializers.SerializerMethodField()
    rating = serializers.SerializerMethodField()
    eta = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Order
        fields = [
            "id",
            "order_status",
            "products",
            "combo",
            "created_at",
            "payable_amount",
            "tracking_url",
            "is_rated",
            "rating",
            "eta",
            "delivery_duration",
        ]

    def get_products(self, obj):
        """Return the product images"""

        related_items = obj.related_order_items.all()

        return OrderProductSerializer(
            [item.product for item in related_items if item.type == CartItemTypeChoice.product], many=True
        ).data

    def get_combo(self, obj):
        """Return the product images"""

        related_items = obj.related_order_items.all()

        return OrderComboSerializer(
            [item.combo for item in related_items if item.type == CartItemTypeChoice.combo], many=True
        ).data

    def get_is_rated(self, obj):
        """
        Checks if the current order has been rated by the associated user.
        """

        return Ratings.objects.filter(order=obj, customer=obj.user).exists()

    def get_rating(self, obj):
        """
        Returns the rating value for the current order if it exists, otherwise None.
        """

        rating = obj.related_ratings.filter(customer=obj.user).first()
        return rating.ratings if rating else None

    def get_eta(self, obj):
        """
        Calculate and return the estimated time of arrival (ETA) for the given object.
        """
        return estimate_delivery_time(obj)


class OrderAddOnsSerializer(AppReadOnlyModelSerializer):
    """
    OrderAddOnsSerializer is a serializer class that inherits from AppReadOnlyModelSerializer.
    """

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = AddOn
        fields = ["id", "identity", "price"]


class AppOrderItemDetailSerializer(AppReadOnlyModelSerializer):

    """
    Serializer class for Order Item Detail
    """

    product = OrderProductSerializer()
    variant = OrderVariantSerializer()
    addons = OrderAddOnsSerializer()
    combo = OrderComboSerializer()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = OrderItem
        fields = ["id", "type", "combo", "combo_detail", "product", "variant", "addons", "quantity", "total_price"]


class AppOrderDetailSerializer(AppReadOnlyModelSerializer):
    """
    Serializer class for Order Detail
    """

    ordered_items = AppOrderItemDetailSerializer(many=True, source="related_order_items")
    address = serializers.SerializerMethodField()
    additional_charges = serializers.SerializerMethodField()
    eta = serializers.SerializerMethodField()
    is_rated = serializers.SerializerMethodField()
    rating = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Order
        fields = [
            "id",
            "order_status",
            "ordered_items",
            "total_price",
            "total_item_price",
            "handling_fee",
            "processing_fee",
            "additional_charges",
            "coupon_discount_amount",
            "coupon_code",
            "is_coin_used",
            "used_coins",
            "gst_amount",
            "delivery_fee",
            "is_free_delivery",
            "payable_amount",
            "saved_amount",
            "delivered_on",
            "created_at",
            "eta",
            "address",
            "delivery_partner_name",
            "delivery_partner_number",
            "tracking_url",
            "is_rated",
            "rating",
            "delivery_duration",
        ]

    def get_address(self, obj):
        """
        Retrieve the address details from the given object.

        Args:
            obj: The object containing address-related attributes.

        Returns:
            dict: A dictionary with the following keys:
                - map_address: The map address of the location.
                - name: The name associated with the address.
                - house_no: The house number.
                - building_block: The building or block information.
                - landmark: A nearby landmark for easier identification.
                - receiver_name: The name of the receiver at the address.
                - label: A label categorizing the address (e.g., 'home', 'work').
        """
        return {
            "map_address": obj.map_address,
            "name": obj.name,
            "house_no": obj.house_no,
            "building_block": obj.building_block,
            "landmark": obj.landmark,
            "receiver_name": obj.receiver_name,
            "label": obj.label,
        }

    def get_additional_charges(self, obj):
        """
        Returns a list of additional charges applied to the order.

        Each additional charge is represented as a dictionary with a name and its corresponding charge amount.
        Currently, this includes the handling fee and processing fee.

        Args:
            obj (Order): The order object being serialized.

        Returns:
            list[dict]: A list of dictionaries, each containing the name and charge amount.
        """
        # NOTE: This method can be extended to include more charges in the future. @Vishnu

        return [
            {"name": "Handling Fee", "charge": obj.handling_fee},
            {"name": "Processing Fee", "charge": obj.processing_fee},
        ]

    def get_eta(self, obj):
        """
        Calculate and return the estimated time of arrival (ETA) for the given object.
        """
        return estimate_delivery_time(obj)

    def get_is_rated(self, obj):
        """
        Checks if the current order has been rated by the associated user.
        """

        return Ratings.objects.filter(order=obj, customer=obj.user).exists()

    def get_rating(self, obj):
        """
        Returns the rating value for the current order if it exists, otherwise None.
        """

        rating = obj.related_ratings.filter(customer=obj.user).first()
        return rating.ratings if rating else None


class OrderCancellationSerializer(serializers.Serializer):
    """
    Serializer for order cancellation
    """

    order = serializers.PrimaryKeyRelatedField(queryset=Order.objects.all())
    reason = serializers.CharField(max_length=255)

    def validate_order(self, value):
        """
        Ensure the order belongs to the current user.
        """
        if value.user != self.context.get("user"):
            raise serializers.ValidationError("Order not Found !")
        return value
