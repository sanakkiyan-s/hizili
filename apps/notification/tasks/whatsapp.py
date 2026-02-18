from celery import shared_task

from apps.access.models import User


@shared_task
def send_whatsapp_notification(user_id, template_name, parameters):
    """
    Sends a WhatsApp notification to a user using the GallaBox API.
    Args:
        user_id (int): The ID of the user to whom the notification will be sent.
        template_name (str): The name of the WhatsApp message template to use.
        parameters (dict): A dictionary of parameters to populate the template.
    Returns:
        dict: A dictionary containing the status and message of the notification attempt.
            - If successful: {"status": "success", "message": "WhatsApp notification sent successfully."}
            - If failed: {"status": "error", "message": <error message from API response>}
    Raises:
        Does not explicitly raise exceptions, but relies on the WhatsappClient and User model for error handling.
    Note:
        This function assumes that the WhatsappClient and User model are correctly implemented and available.
    """

    from apps.notification.helpers import WhatsappClient

    whatsapp_client = WhatsappClient()
    user = User.objects.get_or_none(id=user_id)
    if user is not None:
        response = whatsapp_client.send_template_message(user, template_name, parameters)
        if response.status_code == 200:
            return {"status": "success", "message": "WhatsApp notification sent successfully."}
        else:
            return {"status": "error", "message": response.text}
    else:
        return {"status": "error", "message": "User not found."}
