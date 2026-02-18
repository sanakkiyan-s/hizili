from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer


def send_order_detail_to_kitchen(order):
    """
    Sends order details to the kitchen via a WebSocket channel.
    This function uses Django Channels to send a message to a specific group
    ("kitchen_order_group") containing detailed information about an order.
    The message includes order details, items, customer information, and
    other relevant data.
    """

    channel_layer = get_channel_layer()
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
                        "combo": {"id": item.combo.id, "identity": item.combo.identity} if item.combo else None,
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
