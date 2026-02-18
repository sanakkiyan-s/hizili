from django.urls import path

from apps.order.views import MakePaymentAPIView, VerifyPaymentAPIView

app_name = "order"

API_URL_PREFIX = "api/payment/"

urlpatterns = [
    path(f"{API_URL_PREFIX}make-payment/", MakePaymentAPIView.as_view()),
    path(f"{API_URL_PREFIX}verify-payment/<uuid>/", VerifyPaymentAPIView.as_view()),
]
