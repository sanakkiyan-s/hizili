from django.urls import path

from apps.common.router import AppSimpleRouter
from apps.customer.views import (
    AddressBookCUDAPIView,
    AddressBookListAPIView,
    UserCurrentLocationAPIView,
    ValidateUserCurrentLocationAPIView,
)

app_name = "customer"

API_URL_PREFIX = "api/customer/"

router = AppSimpleRouter()

router.register(f"{API_URL_PREFIX}address/cud", AddressBookCUDAPIView)
router.register(f"{API_URL_PREFIX}address/list", AddressBookListAPIView)

urlpatterns = [
    path(f"{API_URL_PREFIX}current-location/", UserCurrentLocationAPIView.as_view()),
    path(f"{API_URL_PREFIX}validate-current-location/", ValidateUserCurrentLocationAPIView.as_view()),
] + router.urls
