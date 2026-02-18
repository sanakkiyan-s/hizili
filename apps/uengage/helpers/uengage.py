import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


class UengageFlashService:
    def __init__(self):
        self.api_key = settings.UENGAGE_API_KEY
        self.base_url = settings.UENGAGE_BASE_URL
        self.headers = {"Access-Token": self.api_key, "Content-Type": "application/json"}

    def send_delivery_order(self, order):
        """
        Sends order to uEngage Flash for delivery assignment.
        """
        try:
            payload = {
                "storeId": order.kitchen.uengage_store_id,
                "pickup_details": {
                    "name": order.kitchen.identity,
                    "contact_number": str(order.kitchen.poc_number),
                    "address": f"{order.kitchen.address_line1} {order.kitchen.address_line2}, {order.kitchen.area}",
                    "city": "Chennai",
                    "latitude": order.kitchen.latitude,
                    "longitude": order.kitchen.longitude,
                },
                "drop_details": {
                    "name": order.user.name or "Customer",
                    "contact_number": str(order.user.phone_number),
                    "address": order.map_address,
                    "city": "Chennai",
                    "latitude": order.latitude,
                    "longitude": order.longitude,
                },
                "order_details": {
                    "order_total": order.payable_amount,
                    "paid": "true",
                    "vendor_order_id": order.id,
                    "order_source": "pos",
                    "customer_orderId": order.id,
                },
            }
            response = requests.post(f"{self.base_url}createTask", json=payload, headers=self.headers)
            logger.info(f"[uEngage] Sent order {order.id} | Response: {response.status_code} - {response.text}")
            return response.json()

        except Exception as e:
            logger.error(f"[uEngage] Error sending order {order.id}: {str(e)}")
            return {"error": str(e)}

    def cancel_task(self, order):
        """
        Cancels a task associated with the given order.
        """

        try:
            payload = {"storeId": order.kitchen.uengage_store_id, "taskId": order.tracking_id}
            response = requests.post(f"{self.base_url}cancelTask", json=payload, headers=self.headers)
            logger.info(f"[uEngage] cancelled order {order.id} | Response: {response.status_code} - {response.text}")
            return response.json()
        except Exception as e:
            logger.error(f"[uEngage] Error cancellation order {order.id}: {str(e)}")
            return {"error": str(e)}

    def track_the_task(self, order):
        """
        Track the task associated with the given order.
        """

        try:
            payload = {"storeId": order.kitchen.uengage_store_id, "taskId": order.tracking_id}
            response = requests.post(f"{self.base_url}trackTaskStatus", json=payload, headers=self.headers)
            logger.info(f"[uEngage] Task Detail {order.id} | Response: {response.status_code} - {response.text}")
            return response.json()
        except Exception as e:
            logger.error(f"[uEngage] Error in Tracking order {order.id}: {str(e)}")
            return {"error": str(e)}
