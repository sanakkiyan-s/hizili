from django.urls import path

from apps.administration.views import (
    TicketCUDAPIViewSet,
    TicketDashboardAPIView,
    TicketDetailAPIViewSet,
    TicketFileUploadAPIView,
    TicketListAPIViewSet,
)
from apps.common.router import SimpleRouter

router = SimpleRouter()

app_name = "administration"

API_URL_PREFIX = "api/admin/"

router.register(f"{API_URL_PREFIX}ticket/cud", TicketCUDAPIViewSet)
router.register(f"{API_URL_PREFIX}ticket/list", TicketListAPIViewSet)
router.register(f"{API_URL_PREFIX}ticket/detail", TicketDetailAPIViewSet)

urlpatterns = [
    path(f"{API_URL_PREFIX}ticket/file/upload", TicketFileUploadAPIView.as_view()),
    path(f"{API_URL_PREFIX}ticket/dashboard", TicketDashboardAPIView.as_view()),
] + router.urls
