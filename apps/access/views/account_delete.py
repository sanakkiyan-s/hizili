from apps.access.helpers import KeycloakService
from apps.common.views import AppAPIView


class DeleteAccount(AppAPIView):
    """
    DeleteAccount is a view that handles the deactivation
    of a user account. It provides a GET method to deactivate the account and update the user's status in Keycloak.
    """

    def post(self, request):
        try:
            user = self.get_user()
            if not user:
                return self.send_error_response("User not found")

            user.is_active = False
            user.save()
            self.update_keycloak_user(user)

            return self.send_response("Account successfully deactivated")
        except Exception as e:
            return self.send_error_response(f"An error occurred: {str(e)}")

    def update_keycloak_user(self, user):
        """Updates the user in Keycloak if the model is User."""
        try:
            if not user.keycloak_id:
                raise ValueError("User does not have a Keycloak ID")

            json_data = {"keycloak_id": user.keycloak_id, "enabled": user.is_active}
            KeycloakService.update_user(json=json_data, auth=self.get_request().auth)
        except Exception as e:
            raise RuntimeError(f"Failed to update Keycloak user: {str(e)}")
