from django.urls import path

from apps.common.router import AppSimpleRouter
from apps.order.views import InvoiceListAPIViewSet, InvoicePDFAPIView

app_name = "payment"

API_URL_PREFIX = "api/invoice/"

router = AppSimpleRouter()

router.register(f"{API_URL_PREFIX}list", InvoiceListAPIViewSet)

urlpatterns = [
    path(f"{API_URL_PREFIX}generate/<int:order>/", InvoicePDFAPIView.as_view(), name="generate_invoice")  # noqa: E231
] + router.urls
