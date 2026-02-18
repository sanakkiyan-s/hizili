from django.urls import path

from apps.notification.views import SendNotificationView

API_URL_PREFIX = "api/"

urlpatterns = [
    path(f"{API_URL_PREFIX}notification/send/", SendNotificationView.as_view()),
]
