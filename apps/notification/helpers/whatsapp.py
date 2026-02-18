import json

import requests
from django.conf import settings


def get_phone_number(phone_number):
    """
    Cleans the recipient phone number by removing the '+' sign.
    """

    recipient_phone = str(phone_number)
    cleaned_phone_number = recipient_phone.replace("+", "")
    return cleaned_phone_number


class WhatsappClient:
    def __init__(self):
        """
        Initialize the WhatsappClient with the necessary API credentials from settings.
        """

        self.base_url = settings.GALLABOX_BASE_URL
        self.api_key = settings.GALLABOX_API_KEY
        self.api_secret = settings.GALLABOX_API_SECRET
        self.channel_id = settings.GALLABOX_CHANNEL_ID
        self.notifications_enabled = settings.GALLABOX_NOTIFICATION_TOGGLE

    def send_template_message(self, user, template_name, parameters):
        """
        Send a template message using the GallaBox API.
        This method constructs a payload with the template details and sends it to the GallaBox API.
        """

        # Check if WhatsApp notifications are enabled
        if not self.notifications_enabled:
            return {
                "status": "disabled",
                "message": "WhatsApp notifications are turned off.",
            }

        headers = {
            "Content-Type": "application/json",
            "apiKey": self.api_key,
            "apiSecret": self.api_secret,
        }
        payload = {
            "channelId": self.channel_id,
            "channelType": "whatsapp",
            "recipient": {"name": user.name, "phone": get_phone_number(user.phone_number)},
            "whatsapp": {
                "type": "template",
                "template": {
                    "templateName": template_name,
                    "bodyValues": parameters,
                },
            },
        }
        response = requests.post(self.base_url, headers=headers, data=json.dumps(payload))
        return response
