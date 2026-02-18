import asyncio
import json

from asgiref.sync import sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer

from apps.common.utils import estimate_delivery_time
from apps.order.config import OrderStatusChoices
from apps.order.models import Order


class OrderDetailConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer for sending real-time updates of a specific order.

    Behavior:
    - On connect: Joins a group named `order_detail_<order_id>` to receive updates specific to the order.
    - On disconnect: Leaves the group.
    - On receiving an 'order_detail_update' event: Sends the update to the WebSocket client.

    Group Naming Convention:
    - The group name is constructed using the order ID provided in the URL route, e.g., `order_detail_123`.
    """

    async def connect(self):
        """
        Handle WebSocket connection and add the socket to the order detail group.
        """
        self.order_id = self.scope["url_route"]["kwargs"]["order_id"]
        self.group_name = f"order_detail_{self.order_id}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        self.eta_task = asyncio.ensure_future(self.send_eta_loop())
        await self.accept()

    async def disconnect(self, close_code):
        """
        Handle WebSocket disconnection and remove the socket from the order detail group.
        """
        await self.channel_layer.group_discard(self.group_name, self.channel_name)
        self.eta_task.cancel()

    async def order_detail_update(self, event):
        """
        Handle 'order_detail_update' event and send the data to the client.
        If the order status is 'delivered', disconnect the WebSocket.
        """

        await self.send(text_data=json.dumps(event["data"]))

        # Check if the order status is 'delivered' and disconnect if true
        if event["data"].get("order_status") in [
            OrderStatusChoices.delivered,
            OrderStatusChoices.cancelled,
            OrderStatusChoices.payment_failed,
        ]:
            await self.close(code=1000)

    async def send_eta_loop(self):
        """
        Periodically (every 2 minutes) send updated ETA.
        """

        while True:
            try:
                order = await sync_to_async(Order.objects.get_or_none)(pk=self.order_id)

                if order.order_status in [
                    OrderStatusChoices.delivered,
                    OrderStatusChoices.cancelled,
                    OrderStatusChoices.payment_failed,
                ]:
                    break

                # Calculate the estimated time of arrival (ETA) for the order
                eta = await sync_to_async(estimate_delivery_time)(order)

                await self.send(text_data=json.dumps({"type": "eta_update", "estimated_delivery_time": eta}))

            except Exception as e:
                await self.send(text_data=json.dumps({"type": "error", "message": f"ETA estimation failed: {str(e)}"}))

            await asyncio.sleep(120)
