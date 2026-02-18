from django.conf import settings
from rest_framework.permissions import AllowAny

from apps.common.views import AppAPIView


class ForceUpdateAPIView(AppAPIView):
    """
    API to check if app update is required.
    """

    permission_classes = [AllowAny]

    def get(self, request):
        current_version = self.get_request().query_params.get("app_version", None)
        latest_version = settings.LATEST_APP_VERSION
        force_update_version = settings.FORCE_UPDATE_VERSION

        is_updated = True
        is_mandatory = False

        def version_to_tuple(v):
            return tuple(map(int, str(v).split(".")))

        try:
            current_v = version_to_tuple(current_version) if current_version else None
            latest_v = version_to_tuple(latest_version) if latest_version else None
            force_v = version_to_tuple(force_update_version) if force_update_version else None
        except Exception:
            return self.send_error_response({"error": "Invalid version format"})

        if (current_v and force_v) and current_v < force_v:
            is_updated = False
            is_mandatory = True
            return self.send_response({"is_updated": is_updated, "is_mandatory": is_mandatory})

        if (current_v and latest_v) and latest_v > current_v:
            is_updated = False
            is_mandatory = False
            return self.send_response({"is_updated": is_updated, "is_mandatory": is_mandatory})

        return self.send_response({"is_updated": is_updated, "is_mandatory": is_mandatory})
