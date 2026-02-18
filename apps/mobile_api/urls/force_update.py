from django.urls import path

from apps.mobile_api.views import ForceUpdateAPIView

app_name = "mobile_api"

API_URL_PREFIX = "api/"

urlpatterns = [path(f"{API_URL_PREFIX}version-check/", ForceUpdateAPIView.as_view())]
