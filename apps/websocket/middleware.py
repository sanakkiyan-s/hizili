from urllib.parse import parse_qs

from channels.db import database_sync_to_async
from channels.middleware import BaseMiddleware
from rest_framework.exceptions import AuthenticationFailed

from apps.access.authenticator import KeycloakAuthentication


class KeycloakWebSocketAuthMiddleware(BaseMiddleware):
    """
    Custom WebSocket middleware for Django Channels that authenticates connections using
    a JWT token issued by Keycloak. The token can be provided either as a query parameter
    (e.g., `?token=...`) or as an Authorization header in the WebSocket handshake.

    If the token is missing or invalid, the connection is rejected with an appropriate
    WebSocket close code.
    """

    def __init__(self, inner):
        """
        Initializes the middleware with the inner application and sets up the
        Keycloak authentication class instance.

        Args:
            inner: The inner ASGI application to wrap with the middleware.
        """
        self.keycloak_auth = KeycloakAuthentication()
        super().__init__(inner)

    @database_sync_to_async
    def get_user_from_token(self, token):
        return self.keycloak_auth.authenticate_token(token)

    async def __call__(self, scope, receive, send):
        """
        Processes the WebSocket handshake and authenticates the user using the provided
        JWT token. If authentication fails, the connection is closed with an error code.

        The JWT token is looked up in:
        - The query string as `token`
        - The headers as `Authorization: Bearer <token>`

        Args:
            scope: The connection scope containing metadata like headers and query string.
            receive: The ASGI receive callable.
            send: The ASGI send callable.

        Returns:
            The authenticated ASGI application, with the `scope["user"]` populated on success.

        WebSocket Close Codes:
            - 4001: Token missing
            - 4003: Authentication failed
        """
        token = None

        if "query_string" in scope:
            query_params = parse_qs(scope.get("query_string", b"").decode())
            token = query_params.get("token", [None])[0]

        if not token:
            headers = dict(scope.get("headers", []))
            auth_header = headers.get(b"authorization")
            if auth_header:
                try:
                    token = auth_header.decode().split(" ")[1]
                except IndexError:
                    scope["error"] = "Invalid authorization header format"

        if not token:
            await send({"type": "websocket.close", "code": 4001})
            return

        # Authenticate token in a thread-safe way
        try:
            user = await self.get_user_from_token(token)
        except AuthenticationFailed:
            await send({"type": "websocket.close", "code": 4003})
            return

        scope["user"] = user
        return await super().__call__(scope, receive, send)
