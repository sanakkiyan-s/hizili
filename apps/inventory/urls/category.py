from django.urls import path
from rest_framework.routers import SimpleRouter

from apps.inventory.views import (
    CategoryCUDAPIViewSet,
    CategoryDetailAPIView,
    CategoryImageUploadAPIView,
    CategoryListAPIViewSet,
    CommonCategoryListAPIViewSet,
)

app_name = "inventory"

API_URL_PREFIX = "api/inventory/"

router = SimpleRouter()

router.register(f"{API_URL_PREFIX}category/list", CategoryListAPIViewSet)
router.register(f"{API_URL_PREFIX}category/detail", CategoryDetailAPIView)
router.register(f"{API_URL_PREFIX}category/cud", CategoryCUDAPIViewSet)
router.register(f"{API_URL_PREFIX}common/category/list", CommonCategoryListAPIViewSet)

urlpatterns = [
    path(f"{API_URL_PREFIX}category/image/upload/", CategoryImageUploadAPIView.as_view()),
] + router.urls
