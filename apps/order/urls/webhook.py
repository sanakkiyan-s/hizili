from django.urls import path

from apps.order.views import RazorpayWebhookAPIView

app_name = "payment"

API_URL_PREFIX = "api/payment/"

urlpatterns = [
    path(f"{API_URL_PREFIX}webhook/", RazorpayWebhookAPIView.as_view()),
]
