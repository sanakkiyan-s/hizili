from django.urls import path

from apps.access.views import SyncUserWebhookAPIView

app_name = "access"

API_URL_PREFIX = "api/access/"

urlpatterns = [
    path(f"{API_URL_PREFIX}sync-user/", SyncUserWebhookAPIView.as_view()),
]
