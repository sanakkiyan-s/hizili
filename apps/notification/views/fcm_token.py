from drf_spectacular.utils import extend_schema
from fcm_django.models import FCMDevice

from apps.common.views import AppAPIView


class RegisterFCMTokenAPIView(AppAPIView):
    """Register FCM token for user"""

    @extend_schema(
        tags=["Register"],
        operation_id="api_access_register_fcm",
        summary="Register FCM token for user.",
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "device_id": {"type": "string", "description": "fcm token for device"},
                    "device_type": {
                        "type": "string",
                        "description": "User Device type",
                    },
                },
                "required": ["device_id", "device_type"],
                "example": {"device_id": "gdshzvgsvdcbs53476374623", "device_type": "android"},
            }
        },
    )
    def post(self, request):
        """Register FCM token for user"""

        token = request.data.get("device_id")
        device_type = request.data.get("device_type", "android")

        if token:
            device, _ = FCMDevice.objects.get_or_create(
                registration_id=token,
                defaults={"type": device_type, "user": self.get_user()},
            )
            return self.send_response({"detail": ["FCM token registered successfully."]})
        return self.send_error_response({"token": ["Device ID is required."]})
