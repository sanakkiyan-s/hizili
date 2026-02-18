from django.urls import path

from apps.common.router import AppSimpleRouter
from apps.customer.views import BrewMarkCreateAPIViewSet, BrewMarkDeleteAPIView, BrewMarkListAPIViewSet

app_name = "customer"

API_URL_PREFIX = "api/customer/"

router = AppSimpleRouter()

router.register(f"{API_URL_PREFIX}brewmark/create", BrewMarkCreateAPIViewSet)
router.register(f"{API_URL_PREFIX}brewmark/list", BrewMarkListAPIViewSet)

urlpatterns = [path(f"{API_URL_PREFIX}brewmark/delete/", BrewMarkDeleteAPIView.as_view())] + router.urls
