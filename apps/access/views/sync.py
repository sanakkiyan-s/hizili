import json

from django.db import transaction

from apps.access.helpers import generate_referral_code
from apps.access.models import User
from apps.common.views import AppAPIView, NonAuthenticatedAPIMixin
from apps.notification.tasks import send_whatsapp_notification


class SyncUserWebhookAPIView(NonAuthenticatedAPIMixin, AppAPIView):
    """
    API view to handle user syncing via webhook.
    """

    def post(self, request, *args, **kwargs):
        """
        Handle user syncing via webhook.
        """

        data = request.data

        try:
            keycloak_id = data.get("keycloak_id")
            if not keycloak_id:
                return self.send_response({"error": "Can't able to create user"}, status=400)
            phone_number = data.get("phone_number")
            user_type = data.get("user_type")
            user_data = {"phone_number": phone_number, "user_type": user_type}
            with transaction.atomic():
                user, created = User.objects.update_or_create(
                    keycloak_id=keycloak_id,
                    defaults=user_data,
                )
                if created:
                    if not user.referral_code:
                        user.referral_code = generate_referral_code(user.phone_number)
                    user.save()
                    send_whatsapp_notification.delay(
                        user_id=user.id,
                        template_name="hizli_new_welcome_message",
                        parameters={"name": user.name if user.name else "Customer"},
                    )
            return self.send_response({"message": "Webhook received"})
        except (json.JSONDecodeError, KeyError, TypeError) as e:
            return self.send_response({"error": f"Invalid data: {str(e)}"}, status=400)
        except Exception as e:
            return self.send_response({"error": f"Internal server error: {str(e)}"}, status=500)
