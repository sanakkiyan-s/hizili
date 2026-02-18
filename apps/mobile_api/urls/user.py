from django.urls import path

from apps.mobile_api.views import AppUserProfileAPIView

app_name = "mobile_api"

API_URL_PREFIX = "api/"

urlpatterns = [
    path(f"{API_URL_PREFIX}user/profile/", AppUserProfileAPIView.as_view()),
]
