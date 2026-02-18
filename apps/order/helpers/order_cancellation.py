from django.utils import timezone

from apps.kitchen.helpers import update_inventory
from apps.order.config import OrderStatusChoices
from apps.uengage.helpers import UengageFlashService


def cancel_the_order(order, reason=None, is_uengage=False):
    """
    Cancels the given order, updates its cancellation details, reverts inventory changes,
    and notifies the task management service.
    Args:
        order (Order): The order instance to be cancelled.
        reason (str, optional): The reason for the cancellation. Defaults to None.
    Side Effects:
        - Sets the `cancelled_at` timestamp on the order to the current time.
        - Updates the `cancellation_reason` field on the order.
        - Reverts inventory changes associated with the order.
        - Sends a cancellation notification to the task management service.
    """
    ""
    if order.order_status in [
        OrderStatusChoices.delivered,
        OrderStatusChoices.cancelled,
        OrderStatusChoices.payment_failed,
    ]:
        return
    order.order_status = OrderStatusChoices.cancelled
    order.cancelled_at = timezone.now()
    order.cancellation_reason = reason
    update_inventory(order, revert=True)
    if order.tracking_id and not is_uengage:
        UengageFlashService().cancel_task(order)
    return order.save()
