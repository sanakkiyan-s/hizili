from decimal import Decimal

from rest_framework import serializers

from apps.common.serializers import AppReadOnlyModelSerializer, AppWriteOnlyModelSerializer, BaseFileRetrieveSerializer
from apps.customer.config import CartItemTypeChoice
from apps.customer.helpers import (
    check_cart_one_rs_eligible,
    clear_cart_data,
    is_combo_stock_available,
    is_total_product_stock_available,
    is_user_eligible_for_first_three_orders,
)
from apps.customer.models import Cart, CartItem
from apps.inventory.config import CategoryLabelTypeChoices
from apps.inventory.models import AddOn, Combo, Product, Variant
from apps.inventory.serializers import ComboDetailSerializer


class CartAddRemoveSerializer(AppWriteOnlyModelSerializer):
    """Serializer for adding/removing items from cart"""

    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.active(), required=False)
    variant = serializers.PrimaryKeyRelatedField(queryset=Variant.objects.active(), required=False)
    addon = serializers.PrimaryKeyRelatedField(queryset=AddOn.objects.all(), required=False, allow_null=True)
    combo = serializers.PrimaryKeyRelatedField(queryset=Combo.objects.active(), required=False)
    action = serializers.ChoiceField(choices=["add", "remove"], default="add")
    type = serializers.ChoiceField(choices=CartItemTypeChoice.choices, default=CartItemTypeChoice.product)

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = CartItem
        fields = ["type", "combo", "product", "addon", "variant", "action"]

    def validate(self, attrs):
        """Validate the fields."""

        user = self.get_user()
        type = attrs.get("type")
        action = attrs["action"]
        combo = attrs.get("combo")
        product = attrs.get("product")
        variant = attrs.get("variant")
        addon = attrs.get("addon")

        self.validate_fields(
            attrs=attrs, field_names=["combo"] if type == CartItemTypeChoice.combo else ["product", "variant"]
        )

        if type == CartItemTypeChoice.product and variant.product != product:
            raise serializers.ValidationError({"variant": "Invalid variant for the product."})

        if action == "remove":
            if (
                type == CartItemTypeChoice.product
                and not CartItem.objects.filter(cart__user=user, product=product, variant=variant).exists()
            ):
                raise serializers.ValidationError({"error": "Cart item not found."})
            if type == CartItemTypeChoice.combo and not CartItem.objects.filter(cart__user=user, combo=combo).exists():
                raise serializers.ValidationError({"error": "Cart item not found."})

        if action == "add":
            if type == CartItemTypeChoice.product and not is_total_product_stock_available(product, user, variant):
                raise serializers.ValidationError({"error": "Insufficient stock for the selected product."})
            if type == CartItemTypeChoice.combo and not is_combo_stock_available(combo=combo, user=user):
                raise serializers.ValidationError({"error": "Insufficient stock for the selected Combo."})
            if product and addon:
                if addon not in product.addons.all():
                    raise serializers.ValidationError({"addon": "Invalid addon for the selected product."})

            if type == CartItemTypeChoice.product and product.category.label == CategoryLabelTypeChoices.special:
                cart = Cart.objects.filter(user=user).first()
                if (
                    cart
                    and cart.related_cart_items.filter(
                        type=CartItemTypeChoice.product, product__category__label=CategoryLabelTypeChoices.special
                    ).exists()
                ):
                    raise serializers.ValidationError(
                        {"error": "You have already added one special product to the cart."}
                    )

                is_first_three_orders = is_user_eligible_for_first_three_orders(user)

                if not is_first_three_orders:
                    current_value = cart.total_item_price if cart else Decimal("0")
                    if current_value <= Decimal("179"):
                        raise serializers.ValidationError(
                            {"error": f"Add items worth ₹{179 - current_value} more to add this product."}
                        )
                elif is_first_three_orders and not product.is_one_rs_product:
                    current_value = cart.total_item_price if cart else Decimal("0")
                    if current_value <= Decimal("179"):
                        raise serializers.ValidationError(
                            {"error": f"Add items worth ₹{179 - current_value} more to add this product."}
                        )

        return attrs

    def save(self):
        """Handles adding or removing cart items."""

        user = self.get_user()
        type = self.validated_data["type"]
        if type == CartItemTypeChoice.product:
            product, variant, addon = (
                self.validated_data["product"],
                self.validated_data["variant"],
                self.validated_data.get("addon") if self.validated_data.get("addon") else None,
            )
        else:
            combo = self.validated_data["combo"]
        action = self.validated_data["action"]

        cart, _ = Cart.objects.get_or_create(user=user)
        cart_item_data = {
            "type": type,
            "cart": cart,
            "product": product if type == CartItemTypeChoice.product else None,
            "variant": variant if type == CartItemTypeChoice.product else None,
            "combo": combo if type == CartItemTypeChoice.combo else None,
            "addon": addon if type == CartItemTypeChoice.product else None,
        }
        cart_item_data_without_addon = {key: value for key, value in cart_item_data.items() if key != "addon"}
        cart_item = CartItem.objects.filter(**cart_item_data_without_addon).first()

        if action == "add":
            if cart_item:
                cart_item.quantity += 1
                cart_item.addon = cart_item_data.get("addon")
                cart_item.save()
            else:
                cart_item = CartItem.objects.create(**cart_item_data, quantity=1)
        elif action == "remove":
            if cart_item:
                if cart_item.quantity > 1:
                    cart_item.quantity -= 1
                    cart_item.save()
                else:
                    cart_item.delete()

                    if not cart.related_cart_items.exists():
                        clear_cart_data(user)
                check_cart_one_rs_eligible(cart)
            else:
                raise serializers.ValidationError({"error": "Cart item not found."})

        return cart_item


class CartVariantSerializer(AppReadOnlyModelSerializer):
    """Serializer for cart variants"""

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Variant
        fields = ["id", "identity", "price", "offer_price", "quantity", "unit", "actual_price"]


class CartProductSerializer(AppReadOnlyModelSerializer):
    """Serializer for cart products"""

    image = BaseFileRetrieveSerializer()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Product
        fields = ["id", "identity", "image", "type"]


class CartComboSerializer(AppReadOnlyModelSerializer):
    """Serializer for cart products"""

    image = BaseFileRetrieveSerializer()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Combo
        fields = ["id", "identity", "image"]


class CartAddonSerializer(AppReadOnlyModelSerializer):
    """
    Serializer for the AddOn model used in the Cart context.
    """

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = AddOn
        fields = ["id", "identity", "price"]


class CartItemListSerializer(AppReadOnlyModelSerializer):
    """Serializer for cart items"""

    product = CartProductSerializer()
    variant = CartVariantSerializer()
    combo = ComboDetailSerializer()
    addon = CartAddonSerializer()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = CartItem
        fields = ["id", "combo", "product", "variant", "quantity", "total_price", "addon"]


class CartDetailSerializer(AppReadOnlyModelSerializer):
    """Serializer for cart details"""

    cart_items = CartItemListSerializer(source="related_cart_items", many=True, read_only=True)
    coupon = serializers.SerializerMethodField()
    is_coupon_valid = serializers.SerializerMethodField()
    additional_charges = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Cart
        fields = [
            "id",
            "user",
            "cart_items",
            "gst",
            "gst_amount",
            "handling_fee",
            "processing_fee",
            "additional_charges",
            "delivery_fee",
            "is_free_delivery",
            "total_item_price",
            "total_price",
            "actual_amount",
            "payable_amount",
            "saved_amount",
            "coupon",
            "used_coins",
            "coupon_discount_amount",
            "is_coupon_valid",
        ]

    def get_coupon(self, obj):
        """
        Retrieves the coupon code associated with the given object.

        Args:
            obj: The object instance which may have an associated coupon.

        Returns:
            str: The coupon code if a coupon exists; otherwise, an empty string.
        """
        return obj.coupon.coupon_code if obj.coupon else ""

    def get_is_coupon_valid(self, obj):
        """
        Returns whether the coupon applied to the cart is valid.

        Delegates the validation logic to the `is_coupon_valid` method of the `Cart` model,
        which checks the coupon's validity based on the cart and associated user.

        Args:
            obj (Cart): The cart object being serialized.

        Returns:
            bool: True if the coupon is valid for the cart and its user, otherwise False.
        """

        return obj.is_coupon_valid()

    def get_additional_charges(self, obj):
        """
        Returns a list of additional charges applied to the cart.

        Each additional charge is represented as a dictionary with a name and its corresponding charge amount.
        Currently, this includes the handling fee and processing fee.

        Args:
            obj (Cart): The cart object being serialized.

        Returns:
            list[dict]: A list of dictionaries, each containing the name and charge amount.
        """
        # NOTE: This method can be extended to include more charges in the future. @Vishnu

        return [
            {"name": "Handling Fee", "charge": obj.handling_fee},
            {"name": "Processing Fee", "charge": obj.processing_fee},
        ]


class BaseCartDetailSerializer(AppReadOnlyModelSerializer):
    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Cart
        fields = ["id"]

    def to_representation(self, instance):
        cart_items = instance.related_cart_items.select_related("product__image", "combo__image")

        grouped = {}
        for item in cart_items:
            if item.type == CartItemTypeChoice.product:
                product = item.product
                product_pid = product.id
                key = f"product_{product_pid}"

                if key in grouped:
                    grouped[key]["total_quantity"] += item.quantity
                else:
                    grouped[key] = {
                        "product": {
                            "id": product.id,
                            "identity": product.identity,
                            "image": (
                                {"id": product.image.id, "file": product.image.file.url} if product.image else None
                            ),
                        },
                        "total_quantity": item.quantity,
                    }
            else:
                combo = item.combo
                combo_pid = combo.id
                key = f"combo_{combo_pid}"
                if key in grouped:
                    grouped[key]["total_quantity"] += item.quantity
                else:
                    grouped[key] = {
                        "combo": {
                            "id": combo.id,
                            "identity": combo.identity,
                            "image": ({"id": combo.image.id, "file": combo.image.file.url} if combo.image else None),
                        },
                        "total_quantity": item.quantity,
                    }

        total_quantity = sum(item["total_quantity"] for item in grouped.values())
        return {
            "id": instance.id,
            "user": instance.user.id if instance.user else None,
            "cart_items": list(grouped.values()),
            "total_count": total_quantity,
        }
