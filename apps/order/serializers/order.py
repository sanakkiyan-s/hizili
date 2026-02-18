from django.utils import timezone
from rest_framework import serializers

from apps.access.serializers import BaseUserSerializer
from apps.common.serializers import (
    AppReadOnlyModelSerializer,
    AppWriteOnlyModelSerializer,
    BaseIdentityImageSerializer,
    BaseIdentitySerializer,
)
from apps.customer.config import CartItemTypeChoice
from apps.customer.helpers import is_combo_stock_available, is_total_product_stock_available
from apps.customer.models import AddressBook
from apps.inventory.models import AddOn, Combo, Product, Variant
from apps.kitchen.helpers import update_inventory
from apps.kitchen.serializers import BaseKitchenSerializer
from apps.order.config import OrderStatusChoices
from apps.order.helpers import send_order_detail_to_kitchen
from apps.order.models import Invoice, Order, OrderItem
from apps.order.serializers import BaseInvoiceSerializer, InvoiceCreateSerializer
from apps.reward.config import LedgerTransactionChoices, LedgerTypeChoices
from apps.reward.models import CoinLedger


# Base Serializer
class BaseOrderSerializer(AppReadOnlyModelSerializer):
    """Serializer for Order List"""

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Order
        fields = ["id", "payable_amount", "order_status", "kitchen_status", "delivery_partner_status", "created_at"]


class AddOnSerializer(AppReadOnlyModelSerializer):
    class Meta(AppReadOnlyModelSerializer.Meta):
        model = AddOn
        fields = ["id", "identity", "price"]


# Order List
class OrderItemDetailSerializer(AppReadOnlyModelSerializer):
    """Serializer for Order Item List"""

    product = BaseIdentityImageSerializer()
    variant = BaseIdentitySerializer()
    combo = BaseIdentityImageSerializer()
    addons = AddOnSerializer()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = OrderItem
        fields = [
            "id",
            "type",
            "combo",
            "combo_detail",
            "product",
            "variant",
            "quantity",
            "price",
            "total_price",
            "addons",
        ]


class OrderCustomerSerializer(BaseUserSerializer):
    """Serializer for Order List"""

    class Meta(BaseUserSerializer.Meta):
        model = BaseUserSerializer.Meta.model
        fields = BaseUserSerializer.Meta.fields + ["email"]


class OrderListSerializer(BaseOrderSerializer):
    """Serializer for Order List"""

    items = OrderItemDetailSerializer(source="related_order_items", many=True)
    user = OrderCustomerSerializer()
    kitchen = BaseKitchenSerializer()

    class Meta(BaseOrderSerializer.Meta):
        model = BaseOrderSerializer.Meta.model
        fields = BaseOrderSerializer.Meta.fields + [
            "user",
            "kitchen",
            "items",
            "delivery_partner_name",
            "delivery_partner_number",
            "delivery_duration",
        ]


# Order Detail
class OrderDetailSerializer(AppReadOnlyModelSerializer):
    """Serializer for Order List"""

    items = OrderItemDetailSerializer(source="related_order_items", many=True)
    user = OrderCustomerSerializer()
    kitchen = BaseKitchenSerializer()
    invoice = BaseInvoiceSerializer(source="related_invoices", many=True)
    address = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Order
        fields = [
            "id",
            "user",
            "gst",
            "is_coin_used",
            "used_coins",
            "coupon_discount_amount",
            "is_free_delivery",
            "delivery_fee",
            "gst_amount",
            "total_item_price",
            "total_price",
            "payable_amount",
            "saved_amount",
            "order_status",
            "delivery_partner_status",
            "kitchen_status",
            "kitchen",
            "address",
            "created_at",
            "delivered_on",
            "items",
            "invoice",
            "tracking_url",
            "delivery_partner_name",
            "delivery_partner_number",
            "delivery_duration",
        ]

    def get_address(self, obj):
        """
        Retrieve and format the address details of the order.
        """
        address_parts = [
            obj.receiver_name,
            obj.house_no,
            obj.building_block,
            obj.landmark,
            obj.map_address,
        ]
        return ", ".join(filter(None, address_parts))


# Order Create
class OrderItemCreateSerializer(AppWriteOnlyModelSerializer):
    """Order Item CUD Serializer"""

    total_price = serializers.SerializerMethodField()
    price = serializers.SerializerMethodField()
    combo = serializers.PrimaryKeyRelatedField(queryset=Combo.objects.all(), required=False)
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all(), required=False)
    variant = serializers.PrimaryKeyRelatedField(queryset=Variant.objects.all(), required=False)
    type = serializers.ChoiceField(choices=CartItemTypeChoice.choices, default=CartItemTypeChoice.product)
    combo_detail = serializers.SerializerMethodField()

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = OrderItem
        fields = ["combo", "type", "combo_detail", "product", "variant", "quantity", "price", "total_price"]

    def validate(self, attrs):
        if not (attrs.get("product", None) or attrs.get("combo", None)):
            raise serializers.ValidationError({"error": "Select product or combo for add to items"})
        return attrs


class OrderCreateSerializer(AppWriteOnlyModelSerializer):
    """Order CUD Serializer"""

    address = serializers.PrimaryKeyRelatedField(queryset=AddressBook.objects.all())
    order_items = OrderItemCreateSerializer(many=True)
    invoice = InvoiceCreateSerializer()

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = Order
        fields = [
            "user",
            "kitchen",
            "gst",
            "used_coins",
            "delivery_fee",
            "address",
            "order_items",
            "invoice",
        ]

    def validate(self, attrs):
        """
        Validate that the address belongs to the user.
        """
        user = attrs.get("user")
        address = attrs.get("address")
        kitchen = attrs.get("kitchen")
        order_items = attrs.get("order_items")
        coin = attrs.get("used_coins")

        if not order_items:
            self.validate_fields(attrs, field_names=["order_items"])

        if address and address.user != user:
            raise serializers.ValidationError("The selected address does not belong to the user.")

        for item in order_items:
            if item["type"] == CartItemTypeChoice.combo:
                if not is_combo_stock_available(item["combo"], user, kitchen):
                    raise serializers.ValidationError(
                        f"{item['combo'].identity} stock is not available for this kitchen"
                    )
            elif item["type"] == CartItemTypeChoice.product:
                if not is_total_product_stock_available(item["product"], user, item["variant"], kitchen):
                    raise serializers.ValidationError(f"{item['product'].identity} is not available for this kitchen")

        if coin > user.coin:
            serializers.ValidationError({"coin": "You dont have that much coin to use. "})

        return attrs

    def create(self, validated_data):
        """Create an order with its order items and retrieve address details."""

        user = validated_data.get("user")
        order_items_data = validated_data.pop("order_items")
        invoice = validated_data.pop("invoice")
        address = validated_data.pop("address")
        total_price = 0

        validated_data.update(
            {
                "map_address": address.map_address,
                "name": address.name,
                "house_no": address.house_no,
                "building_block": address.building_block,
                "receiver_name": address.receiver_name,
                "latitude": address.latitude,
                "longitude": address.longitude,
            }
        )

        order = Order.objects.create(**validated_data)

        for item_data in order_items_data:
            # Determine the price based on the item type
            if item_data["type"] == CartItemTypeChoice.product:
                item_data["price"] = item_data["variant"].actual_price
            else:
                item_data["price"] = item_data["combo"].discounted_price

            # Calculate the total price for the item
            item_total_price = item_data["price"] * item_data["quantity"]
            total_price += item_total_price

            # Retrieve combo details if the item is a combo
            if item_data["type"] == CartItemTypeChoice.combo:
                combo_items = item_data["combo"].related_comboitems()
                item_data["combo_detail"] = {
                    "products": [
                        {
                            "product": item.product.identity,
                            "variant": {
                                "name": item.variant.identity,
                                "price": item.variant.price,
                            },
                            "quantity": item.quantity,
                            "total_price": item.price,
                        }
                        for item in combo_items
                    ],
                    "total_price": item_data["combo"].total_price,
                    "discounted_price": item_data["combo"].discounted_price,
                }
            else:
                item_data["combo_detail"] = None

            # Create the order item
            OrderItem.objects.create(order=order, total_price=item_total_price, **item_data)

        # Update the order's total price and other related fields
        order.total_item_price = total_price
        order.total_price = total_price + (order.delivery_fee or 0)
        coin = 0
        if order.used_coins > 0:
            coin = min(order.total_price, order.used_coins)
            order.is_coin_used = True
            ledger = CoinLedger.objects.create(
                user=order.user,
                type=LedgerTypeChoices.debit,
                transaction=LedgerTransactionChoices.coin_used,
                coin=order.used_coins,
                order=order,
            )
            ledger.update_coin()
        order.gst_amount = (order.total_price * (order.gst or 0)) / 100
        amount_without_roundoff = round((order.total_price + order.gst_amount) - coin, 2)
        order.round_off = -(round((amount_without_roundoff - round(amount_without_roundoff)), 2))
        order.payable_amount = amount_without_roundoff + order.round_off

        if invoice:
            paid_amount = order.payable_amount
            paid_on = timezone.now()
            month = paid_on.month
            year = paid_on.year

            Invoice.objects.create(
                user=user,
                order=order,
                paid_amount=paid_amount,
                paid_on=paid_on,
                month=month,
                year=year,
                transaction_id=invoice["transaction_id"],
                transaction_method=invoice["transaction_method"],
            )

        # Save the updated order
        send_order_detail_to_kitchen(order)
        order.save()
        update_inventory(order)

        return order

    def get_meta(self) -> dict:
        """Meta for frontend"""

        return {"order_status": self.serialize_choices(OrderStatusChoices.values)}
