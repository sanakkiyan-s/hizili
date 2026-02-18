from celery import shared_task
from django.conf import settings

from apps.notification.helpers import send_fcm_notification


@shared_task
def send_push_notification(user_id, title, body, data=None):
    """
    Sends a push notification to a specific user using Firebase Cloud Messaging (FCM).
    Args:
        user_id (str): The unique identifier of the user to whom the notification will be sent.
        title (str): The title of the notification.
        body (str): The body content of the notification.
        data (dict, optional): Additional data to include in the notification payload. Defaults to None.
    Returns:
        Any: The response from the FCM notification sending process.
    """

    return send_fcm_notification(user_id, title, body, data=data) if settings.PUSH_NOTIFICATION_ON else None
