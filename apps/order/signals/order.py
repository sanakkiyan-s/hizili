import logging

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.conf import settings
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from apps.administration.config import SystemLogActionChoice
from apps.common.mixins import LoggingMixin
from apps.notification.tasks import send_push_notification
from apps.order.config import KitchenStatusChoices, OrderStatusChoices
from apps.order.models import Order
from apps.reward.config import LedgerTransactionChoices, LedgerTypeChoices
from apps.reward.models import CoinLedger
from apps.uengage.helpers import UengageFlashService

logger = logging.getLogger(__name__)


@receiver(post_save, sender=Order)
def handle_kitchen_status_preparing(sender, instance, created, **kwargs):
    """
    Handles actions when an Order is newly created and has kitchen_status set to 'preparing'.

    If the order meets the following conditions:
    - It is newly created (not an update),
    - The kitchen status is 'preparing',
    - The tracking ID has not been set,
    - The UENGAGE integration is enabled (`settings.UENGAGE_ON`),

    Then it triggers the `UengageFlashService` to send the order for delivery task creation.
    On success, it saves the returned task ID to the order's `tracking_id`.

    Any errors encountered during this process are logged.
    """

    try:
        if (
            instance.kitchen_status == KitchenStatusChoices.preparing
            and instance.tracking_id is None
            and settings.UENGAGE_ON
        ):
            response = UengageFlashService().send_delivery_order(instance)
            if response["status"]:
                instance.tracking_id = response["taskId"]
                instance.save()

    except Exception as e:
        logger.error(f"[Kitchen Status] Error handling Status update: {str(e)}")
        pass


@receiver(post_save, sender=Order)
def order_status_update_signal(sender, instance, created, **kwargs):
    """
    Signal to notify clients via WebSocket when an existing order is updated.

    This signal triggers only on updates (not on creation) of the `Order` instance.
    It sends a WebSocket message to the order-specific group channel (`order_detail_<order_id>`)
    with relevant order details such as:
    - `order_status`
    - `delivery_partner_status`
    - `kitchen_status`
    - `modified_at`
    - `delivered_on`

    This enables real-time updates on the frontend for users viewing a specific order's details.
    """

    if not created:
        channel_layer = get_channel_layer()
        detail_group = f"order_detail_{instance.id}"
        async_to_sync(channel_layer.group_send)(
            detail_group,
            {
                "type": "order_detail_update",
                "data": {
                    "order_id": instance.id,
                    "order_status": instance.order_status,
                    "tracking_url": instance.tracking_url,
                    "delivery_partner_name": instance.delivery_partner_name,
                    "delivery_partner_number": instance.delivery_partner_number,
                    "modified_at": str(instance.modified_at),
                    "delivered_on": str(instance.delivered_on),
                },
            },
        )
        if (
            instance.kitchen_status == KitchenStatusChoices.ready
            and getattr(instance, "_old_kitchen_status", None) != KitchenStatusChoices.ready
        ):
            send_push_notification.delay(
                instance.user_id,
                "Order Being Prepared",
                "Your food is being freshly prepared. Get ready for a tasty meal",
            )
        if (
            instance.order_status == OrderStatusChoices.on_the_way
            and getattr(instance, "_old_order_status", None) != OrderStatusChoices.on_the_way
        ):
            send_push_notification.delay(
                instance.user_id, "Order Out for Delivery", "Your food is on its way! Track your delivery live"
            )
            if instance.kitchen_status != KitchenStatusChoices.picked:
                instance.kitchen_status = KitchenStatusChoices.picked
                instance.save(update_fields=["kitchen_status"])
        if (
            instance.order_status == OrderStatusChoices.arrived_doorstep
            and getattr(instance, "_old_order_status", None) != OrderStatusChoices.arrived_doorstep
        ):
            send_push_notification.delay(
                instance.user_id,
                "We've Reached Your Doorstep",
                "Your order has arrived at your doorstep! Please collect it.",
            )

        if instance.order_status == OrderStatusChoices.delivered:
            coin = min((instance.payable_amount // 100), 3)
            if coin > 0:
                ledger = CoinLedger.objects.create(
                    user=instance.user,
                    type=LedgerTypeChoices.credit,
                    transaction=LedgerTransactionChoices.order_bonus,
                    coin=coin,
                    order=instance,
                )
                ledger.update_coin()

            if instance.is_coin_used and instance.used_coins > 0:
                ledger = CoinLedger.objects.create(
                    user=instance.user,
                    type=LedgerTypeChoices.debit,
                    transaction=LedgerTransactionChoices.coin_used,
                    coin=instance.used_coins,
                    order=instance,
                )
            if (
                instance.order_status == OrderStatusChoices.delivered
                and getattr(instance, "_old_order_status", None) != OrderStatusChoices.delivered
            ):
                send_push_notification.delay(
                    instance.user_id,
                    "Order Delivered",
                    "Enjoy your meal! Let us know how we did by rating your order.",
                )

        if instance.order_status in [OrderStatusChoices.cancelled, OrderStatusChoices.payment_failed]:
            if instance.is_coin_used and instance.used_coins > 0:
                instance.user.coin = instance.used_coins
                instance.user.save()  # return the coin to the user if order was cancelled


@receiver(pre_save, sender=Order)
def log_order_update(sender, instance, **kwargs):
    if instance.pk:
        try:
            old_instance = Order.objects.get(pk=instance.pk)

            # Attach old statuses for post_save usage
            instance._old_order_status = old_instance.order_status
            instance._old_kitchen_status = old_instance.kitchen_status

            # Logging as before
            LoggingMixin().log_update(
                old_instance, instance, SystemLogActionChoice.changed, exclude_fields=["delivered_on", "cancelled_at"]
            )
        except Order.DoesNotExist:
            pass
