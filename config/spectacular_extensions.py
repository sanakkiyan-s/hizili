from drf_spectacular.extensions import OpenApiAuthenticationExtension


class KeycloakAuthenticationScheme(OpenApiAuthenticationExtension):
    target_class = "apps.access.authenticator.KeycloakAuthentication"  # Ensure the correct path
    name = "KeycloakAuth"

    def get_security_definition(self, auto_schema):
        return {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "Authentication using Keycloak Access Token",
        }
