import hashlib

import jwt
from django.conf import settings
from django.core.cache import cache
from keycloak import KeycloakOpenID
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from apps.access.models import User


class KeycloakAuthentication(BaseAuthentication):
    """
    Custom authentication class for Django REST Framework that authenticates requests
    using a JWT token issued by Keycloak. This class can also be used for WebSocket
    authentication where only the token is available, without a DRF request object.
    """

    def __init__(self):
        """
        Initializes the Keycloak OpenID client using configuration from Django settings.
        """

        self.keycloak_openid = KeycloakOpenID(
            server_url=settings.KEYCLOAK_SERVER_URL,
            client_id=settings.KEYCLOAK_CLIENT_ID,
            realm_name=settings.KEYCLOAK_REALM,
            client_secret_key=settings.KEYCLOAK_CLIENT_SECRET,
        )

    def authenticate(self, request):
        """
        Authenticates a standard HTTP request by extracting and validating the JWT token
        from the Authorization header.

        Args:
            request: Django REST Framework request object.

        Returns:
            A tuple of (user, token) if authentication succeeds.

        Raises:
            AuthenticationFailed: If the token is missing, invalid, or the user is not found.
        """

        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return None

        try:
            scheme, token = auth_header.split(" ")
            if scheme.lower() != "bearer":
                raise AuthenticationFailed("Invalid authentication scheme")
        except ValueError:
            raise AuthenticationFailed("Invalid token header. No credentials provided.")

        try:
            # Hash the token to create a shorter cache key
            cache_key = hashlib.sha256(token.encode("utf-8")).hexdigest()

            # Check if the token is cached
            cached_payload = cache.get(cache_key)
            if cached_payload:
                payload = cached_payload
            else:
                # Validate token using Keycloak's public key locally
                payload = self._validate_token(token)

                # Cache the payload for reuse with a hashed cache key
                cache.set(cache_key, payload, timeout=300)

        except Exception as e:
            raise AuthenticationFailed(f"Invalid token: {str(e)}")

        # Attempt to find the user in the Django user table
        user = User.objects.filter(phone_number=payload.get("preferred_username")).first()
        if not user:
            raise AuthenticationFailed("User not found in the database")

        return (user, token)

    def authenticate_token(self, token):
        """
        Authenticates a JWT token directly, useful for cases like WebSocket connections
        where a request object is not available.

        Args:
            token: Raw JWT token string.

        Returns:
            The authenticated Django user.

        Raises:
            AuthenticationFailed: If token is invalid or user is not found.
        """
        try:
            cache_key = hashlib.sha256(token.encode("utf-8")).hexdigest()
            payload = cache.get(cache_key)

            if not payload:
                payload = self._validate_token(token)
                cache.set(cache_key, payload, timeout=300)

        except Exception as e:
            raise AuthenticationFailed(f"Invalid token: {str(e)}")

        user = User.objects.filter(phone_number=payload.get("preferred_username")).first()
        if not user:
            raise AuthenticationFailed("User not found in the database")

        return user

    def _validate_token(self, token):
        """
        Validates the given JWT token using the public key fetched from Keycloak.

        Args:
            token: The JWT token to validate.

        Returns:
            The decoded token payload.

        Raises:
            AuthenticationFailed: If the token is expired, malformed, or cannot be verified.
        """
        try:
            # Fetch the public key from Keycloak's JWKS endpoint
            keycloak_public_key = self.keycloak_openid.public_key()

            # Ensure the public key has the correct format
            if not keycloak_public_key.startswith("-----BEGIN PUBLIC KEY-----"):
                keycloak_public_key = f"-----BEGIN PUBLIC KEY-----\n{keycloak_public_key}\n-----END PUBLIC KEY-----"

            # Decode and verify the JWT token using the public key
            payload = jwt.decode(token, keycloak_public_key, algorithms=["RS256"], options={"verify_aud": False})
            return payload

        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed("Token has expired")
        except jwt.InvalidAudienceError:
            raise AuthenticationFailed("Invalid audience in token")
        except jwt.InvalidIssuerError:
            raise AuthenticationFailed("Invalid issuer in token")
        except jwt.PyJWTError as e:
            raise AuthenticationFailed(f"Failed to validate token: {str(e)}")
