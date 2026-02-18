from django.urls import path

from apps.notification.views import RegisterFCMTokenAPIView

API_URL_PREFIX = "api/"

urlpatterns = [
    path(f"{API_URL_PREFIX}register/fcm/", RegisterFCMTokenAPIView.as_view()),
]
