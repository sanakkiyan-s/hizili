import asyncio
import json

from asgiref.sync import sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer

from apps.kitchen.models import Kitchen


class KitchenStatusConsumer(AsyncWebsocketConsumer):
    """
    KitchenStatusConsumer is a WebSocket consumer that manages the
    connection, disconnection, and real-time status updates for a kitchen.
    It allows updating the kitchen's online/offline status using WebSocket messages.

    Messages:
        - {"status": "online"}  -> Set kitchen as online.
        - {"status": "offline"} -> Set kitchen as offline.
    """

    disconnect_tasks = {}

    async def connect(self):
        self.user = self.scope["user"]
        if self.user.is_authenticated:
            self.kitchen = await sync_to_async(Kitchen.objects.get_or_none)(kitchen_user=self.user)
            if self.kitchen:
                await self.accept()
                await self.channel_layer.group_add("kitchen_order_group", self.channel_name)
                task = self.disconnect_tasks.pop(self.user.id, None)
                if task:
                    task.cancel()
        else:
            await self.close()

    async def disconnect(self, close_code):
        if hasattr(self, "kitchen") and self.kitchen:
            # Start delayed task to set kitchen offline
            self.disconnect_tasks[self.user.id] = asyncio.create_task(self.delayed_disconnect())

    # async def set_kitchen_status(self, is_online):
    #     """Updates the kitchen's online status."""
    #     if self.kitchen:
    #         self.kitchen.is_open = is_online
    #         await sync_to_async(self.kitchen.save)()

    async def delayed_disconnect(self):
        """Waits for 30 seconds before setting the kitchen offline."""
        await asyncio.sleep(15)

        # If reconnected within 30 seconds, cancel the status update
        if self.user.id in self.disconnect_tasks:
            # await self.set_kitchen_status(False)
            del self.disconnect_tasks[self.user.id]

    async def order_to_kitchen(self, event):
        """
        Behavior:
            - Extracts the order data from the event.
            - Checks if the order's kitchen matches the current user's kitchen.
            - If matched, serializes the order data to JSON and sends it to the WebSocket client.
        """

        data = event["data"]
        if hasattr(data, "data"):
            data = data.data

        # Only send to the kitchen matching the current user's kitchen
        if self.kitchen and str(data.get("kitchen")) == str(self.kitchen.id):
            await self.send(text_data=json.dumps(data))
