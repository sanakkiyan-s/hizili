from fcm_django.models import FCMDevice
from firebase_admin import messaging


def send_fcm_notification(user_ids, title, body, data=None):
    """
    Sends push notifications to one or multiple devices.

    :param user_ids: List of user IDs or a single user ID
    :param title: Notification title
    :param body: Notification body
    :param data: Additional data payload (optional)
    :return: Firebase response
    """
    if not user_ids:
        return {"error": "No valid user IDs provided"}

    # Ensure user_ids is a list
    if not isinstance(user_ids, list):
        user_ids = [user_ids]

    device_ids = list(FCMDevice.objects.filter(user_id__in=user_ids).values_list("registration_id", flat=True))
    if not device_ids:
        return {"error": "No FCM tokens found for users"}

    # Send notifications one by one (Firebase V1 API does not use send_multicast)
    success_count = 0
    failure_count = 0

    for token in device_ids:
        message = messaging.Message(
            notification=messaging.Notification(title=title, body=body), token=token, data=data if data else {}
        )
        try:
            messaging.send(message)
            success_count += 1
        except Exception as e:
            failure_count += 1
            print(f"Failed to send notification to {token}: {str(e)}")

    return {"success_count": success_count, "failure_count": failure_count}
