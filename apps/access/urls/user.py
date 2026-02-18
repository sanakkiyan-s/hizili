from django.urls import path

from apps.access.views import (
    ProfilePictureUploadAPIView,
    UserListAPIViewSet,
    UserProfileAPIView,
    UserProfileUpdateAPIView,
)
from apps.common.router import SimpleRouter

router = SimpleRouter()

app_name = "access"

API_USER_URL_PREFIX = "api/user/"

router.register(f"{API_USER_URL_PREFIX}list", UserListAPIViewSet)

urlpatterns = [
    path(f"{API_USER_URL_PREFIX}profile/picture/upload", ProfilePictureUploadAPIView.as_view()),
    path(f"{API_USER_URL_PREFIX}profile", UserProfileAPIView.as_view()),
    path(f"{API_USER_URL_PREFIX}profile/update", UserProfileUpdateAPIView.as_view()),
] + router.urls
