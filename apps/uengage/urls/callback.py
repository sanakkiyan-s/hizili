from django.urls import path

from apps.uengage.views import UengageCallbackAPIView

app_name = "uengage"

API_URL_PREFIX = "api/uengage/"

urlpatterns = [
    path(f"{API_URL_PREFIX}callback/", UengageCallbackAPIView.as_view()),
]
