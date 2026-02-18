"""
ASGI config for hizli-backend project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.0/howto/deployment/asgi/
"""

import os

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from channels.routing import ProtocolTypeRouter, URLRouter  # noqa
from django.core.asgi import get_asgi_application  # noqa

from apps.websocket.middleware import KeycloakWebSocketAuthMiddleware  # noqa
from apps.websocket.routing import websocket_urlpatterns  # noqa

application = ProtocolTypeRouter(
    {
        "http": get_asgi_application(),
        "websocket": KeycloakWebSocketAuthMiddleware(URLRouter(websocket_urlpatterns)),
    }
)
