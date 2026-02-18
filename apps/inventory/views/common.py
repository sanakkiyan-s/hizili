from django.apps import apps
from django.shortcuts import get_object_or_404
from rest_framework import status

from apps.access.helpers import KeycloakService
from apps.common.views import AppAPIView
from apps.inventory.serializers import GenericActiveFieldSerializer


class StatusFieldUpdateView(AppAPIView):
    """
    A generic API view for dynamically updating any field of a model instance.

    This view allows partial updates to any field of a specified model instance.
    It is flexible and can be used for multiple models defined in the MODEL_APP_MAPPING.

    Key Features:
    - Supports partial updates for any field of a model instance.
    - Automatically updates corresponding user data in Keycloak if the model is User.
    - Deactivates related products if the model is Category and is deactivated.

    Methods:
        put(request, model_name, pk):
            Partially updates a specified field of a model instance.

    Example Usage:
        PUT /api/status-update/<str:model_name>/<int:pk>/
        Request Body: {"is_active": true}

    Attributes:
        serializer_class (Serializer): The serializer class used for validation.
        MODEL_APP_MAPPING (dict): A dictionary mapping model names to their respective app labels.
    """

    serializer_class = GenericActiveFieldSerializer

    MODEL_APP_MAPPING = {
        "product": "inventory",
        "category": "inventory",
        "combo": "inventory",
        "addon": "inventory",
        "specialmenudate": "inventory",
        "kitchen": "kitchen",
        "user": "access",
        "ticket": "administration",
        "coupon": "order",
    }

    def put(self, request, model_name, pk):
        """
        Partially updates a specified field of a model instance.
        """

        model_class = self.get_model_class(model_name)
        if not model_class:
            return self.error_response("Invalid model name.")

        obj = get_object_or_404(model_class, pk=pk)

        field, value = self.get_field_and_value(request)
        if not field or not hasattr(obj, field):
            return self.error_response("Invalid field or field does not exist.")

        self.update_field(obj, field, value)

        if model_name.lower() == "user":
            self.update_keycloak_user(obj)

        if model_name.lower() == "category" and field == "is_active" and value is False:
            self.deactivate_related_products(obj)

        return self.send_response({"message": "Field updated successfully"}, status=status.HTTP_200_OK)

    def get_model_class(self, model_name):
        """Returns the model class for the given model name."""

        app_label = self.MODEL_APP_MAPPING.get(model_name.lower())
        if not app_label:
            return None
        return apps.get_model(app_label=app_label, model_name=model_name.lower())

    def get_field_and_value(self, request):
        """Extracts the first field and value from the request data."""

        return next(iter(request.data.items()), (None, None))

    def update_field(self, obj, field, value):
        """Updates the specified field of the object."""

        setattr(obj, field, value)
        obj.save()

    def update_keycloak_user(self, user):
        """Updates the user in Keycloak if the model is User."""

        json_data = {"keycloak_id": user.keycloak_id, "enabled": user.is_active}
        KeycloakService.update_user(json=json_data, auth=self.get_request().auth)

    def deactivate_related_products(self, category):
        """
        Deactivates related products when a category is deactivated.
        Assumes the related products are accessible via `related_products`.
        """

        category.related_products.update(is_active=False)

    def error_response(self, message):
        """Returns a standardized error response."""

        return self.send_response({"error": message}, status=status.HTTP_400_BAD_REQUEST)
