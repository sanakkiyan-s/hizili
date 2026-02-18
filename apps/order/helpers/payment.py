from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db import transaction

from apps.common.mixins import LoggingMixin
from apps.customer.helpers import clear_cart_data, get_nearest_kitchen
from apps.customer.models import AddressBook
from apps.order.config import OrderStatusChoices


def create_order_from_cart(user, payment=None, order_status=OrderStatusChoices.order_placed):
    """
    Creates an Order instance from a user's Cart and handles related operations.

    This function:
        1. Retrieves the user's cart and selected address.
        2. Validates that the cart exists and contains items.
        3. Determines the nearest kitchen for the user.
        4. Creates an Order object with all relevant pricing, address, and payment details.
        5. Creates OrderItem objects for each item in the cart, including combo details if present.
        6. Deletes cart items if the order status is 'order_placed'.
        7. Logs the order creation.
        8. Notifies the kitchen via a channel layer group message.

    Args:
        user (User): The user placing the order.
        payment: The payment instance or details associated with the order.
        order_status (str, optional): Status of the order (default is 'order_placed').

    Returns:
        Order: The newly created Order instance.

    Raises:
        ValueError: If the cart is empty or not found.
    """
    from apps.customer.models import Cart
    from apps.order.models import Order, OrderItem

    channel_layer = get_channel_layer()
    cart = Cart.objects.filter(user=user).first()
    address = AddressBook.objects.filter(user=user, is_selected=True).first()
    kitchen = get_nearest_kitchen(user)
    address_data = {}
    if address:
        address_data = {
            "map_address": address.map_address,
            "name": address.name,
            "house_no": address.house_no,
            "building_block": address.building_block,
            "landmark": address.landmark,
            "receiver_name": address.receiver_name,
            "label": address.label,
            "latitude": address.latitude,
            "longitude": address.longitude,
        }
    if not cart or not cart.related_cart_items.exists():
        raise ValueError("Cart is empty.")
    with transaction.atomic():
        order = Order.objects.create(
            user=user,
            gst=cart.gst,
            gst_amount=cart.gst_amount,
            handling_fee=cart.handling_fee,
            processing_fee=cart.processing_fee,
            is_free_delivery=cart.is_free_delivery,
            delivery_fee=cart.delivery_fee,
            total_item_price=cart.total_item_price,
            total_price=cart.total_price,
            coupon_discount_amount=cart.coupon_discount_amount,
            actual_amount=cart.actual_amount,
            is_coin_used=cart.is_coin_used,
            used_coins=cart.used_coins,
            round_off=cart.round_off,
            payable_amount=cart.payable_amount,
            saved_amount=cart.saved_amount,
            order_status=order_status,
            kitchen=kitchen,
            coupon_code=cart.coupon.coupon_code if cart.coupon else "",
            coupon=cart.coupon,
            payment=payment,
            **address_data,
        )
        order_items = [
            OrderItem(
                order=order,
                type=item.type,
                combo=item.combo,
                combo_detail=(
                    {
                        "products": [
                            {
                                "product": combo_item.product.identity,
                                "variant": {
                                    "name": combo_item.variant.identity,
                                    "price": combo_item.variant.price,
                                },
                                "quantity": combo_item.quantity,
                                "total_price": combo_item.price,
                            }
                            for combo_item in item.combo.related_comboitems.all()
                        ],
                        "total_item_price": item.combo.total_price,
                        "discount": item.combo.discount_value,
                        "discount_type": item.combo.discount_type,
                        "discounted_price": item.combo.discounted_price,
                    }
                    if item.combo
                    else None
                ),
                product=item.product,
                variant=item.variant,
                addons=item.addon,
                quantity=item.quantity,
                price=item.variant.actual_price if item.variant else item.combo.discounted_price,
                total_price=item.total_price,
            )
            for item in cart.related_cart_items.all()
        ]
        OrderItem.objects.bulk_create(order_items)
        if order_status == OrderStatusChoices.order_placed:
            cart.used_coins = 0
            cart.is_coin_used = False
            cart.save()
            cart.related_cart_items.all().delete()
            LoggingMixin().log_create(order)
            clear_cart_data(user)
            async_to_sync(channel_layer.group_send)(
                "kitchen_order_group",
                {
                    "type": "order_to_kitchen",
                    "data": {
                        "order_id": order.id,
                        "created_at": order.created_at.isoformat(),
                        "kitchen": order.kitchen.id,
                        "items": [
                            {
                                "type": item.type,
                                "product": getattr(item.product, "identity", None) if item.product else None,
                                "variant": (
                                    {
                                        "name": getattr(item.variant, "identity", None),
                                        "price": getattr(item.variant, "price", None),
                                    }
                                    if item.variant
                                    else None
                                ),
                                "combo": {"id": item.combo.id, "identity": item.combo.identity}
                                if item.combo
                                else None,
                                "combo_detail": item.combo_detail if item.combo_detail else None,
                                "quantity": item.quantity,
                                "total_price": item.total_price,
                            }
                            for item in order.related_order_items.all()
                        ],
                        "total_bill": order.payable_amount,
                        "customer": {
                            "profile_pic": (
                                getattr(order.user.profile_picture, "get_file", None)
                                if getattr(order.user, "profile_picture", None)
                                else None
                            ),
                            "name": getattr(order.user, "name", None),
                            "phone_number": (
                                str(getattr(order.user, "phone_number", ""))
                                if getattr(order.user, "phone_number", None)
                                else None
                            ),
                        },
                    },
                },
            )

    return order
