import logging

from django.utils import timezone

from apps.common.views import AppAPIView, NonAuthenticatedAPIMixin
from apps.order.config import DeliveryPartnerStatusChoices, KitchenStatusChoices, OrderStatusChoices
from apps.order.helpers import cancel_the_order
from apps.order.models import Order

logger = logging.getLogger(__name__)


class UengageCallbackAPIView(NonAuthenticatedAPIMixin, AppAPIView):
    """
    Uengage callback api.
    """

    UENGAGE_STATUS_MAPPING = {
        "ACCEPTED": {
            "kitchen_status": KitchenStatusChoices.preparing,
            "order_status": OrderStatusChoices.preparing,
            "delivery_partner_status": DeliveryPartnerStatusChoices.assign_pending,
        },
        "ALLOTTED": {
            "delivery_partner_status": DeliveryPartnerStatusChoices.on_the_way_to_kitchen,
        },
        "ARRIVED": {
            "delivery_partner_status": DeliveryPartnerStatusChoices.arrived_kitchen,
        },
        "DISPATCHED": {
            "kitchen_status": KitchenStatusChoices.picked,
            "order_status": OrderStatusChoices.on_the_way,
            "delivery_partner_status": DeliveryPartnerStatusChoices.on_the_way_to_customer,
        },
        "ARRIVED_CUSTOMER_DOORSTEP": {
            "order_status": OrderStatusChoices.arrived_doorstep,
            "delivery_partner_status": DeliveryPartnerStatusChoices.arrived_customer_doorstep,
        },
        "DELIVERED": {
            "order_status": OrderStatusChoices.delivered,
            "delivery_partner_status": DeliveryPartnerStatusChoices.delivered,
        },
    }

    def post(self, request):
        """post method to handle callback api."""

        try:
            data = request.data
            order_data = data.get("data", {})
            order_id = order_data.get("orderId")
            status_code = data.get("status_code")
            if not order_id or not status_code:
                return self.send_response()

            order = Order.objects.get_or_none(id=order_id)
            if not order:
                return self.send_response()
            if order.tracking_id == order_data.get("taskId"):
                # Update tracking info
                order.tracking_url = order_data.get("tracking_url")
                order.delivery_partner_name = order_data.get("rider_name", "")
                order.delivery_partner_number = order_data.get("rider_contact", "")

                # Apply status mappings
                status_updates = self.UENGAGE_STATUS_MAPPING.get(status_code, {})
                if "kitchen_status" in status_updates:
                    order.kitchen_status = status_updates["kitchen_status"]
                if "order_status" in status_updates:
                    order.order_status = status_updates["order_status"]
                if "delivery_partner_status" in status_updates:
                    order.delivery_partner_status = status_updates["delivery_partner_status"]
                if status_code == "DELIVERED":
                    order.delivered_on = timezone.now()
                if status_code == "CANCELLED":
                    cancel_the_order(order, "Delivery partner Not Available", True)

                order.save()
            return self.send_response()
        except Exception as e:
            logger.error(f"[uEngage Callback] Error handling callback: {str(e)}")
            return self.send_response()
