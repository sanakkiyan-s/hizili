from django.urls import path

from apps.websocket.consumers import KitchenStatusConsumer, OrderDetailConsumer

websocket_urlpatterns = [
    path("ws/order/<int:order_id>/", OrderDetailConsumer.as_asgi()),
    path("ws/kitchen/status/", KitchenStatusConsumer.as_asgi()),
]
