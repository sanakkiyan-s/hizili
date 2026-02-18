from django.urls import path
from rest_framework.routers import SimpleRouter

from apps.inventory.views import (
    ProductCUDAPIViewSet,
    ProductDashboardAPIViewSet,
    ProductDetailAPIView,
    ProductImageUploadAPIView,
    ProductListAPIViewSet,
    ProductVariantListAPIViewSet,
    StatusFieldUpdateView,
    VariantDeleteAPIView,
)

app_name = "inventory"

API_URL_PREFIX = "api/inventory/"

router = SimpleRouter()

router.register(f"{API_URL_PREFIX}product/list", ProductListAPIViewSet)
router.register(f"{API_URL_PREFIX}product-variant/list", ProductVariantListAPIViewSet)
router.register(f"{API_URL_PREFIX}product/detail", ProductDetailAPIView)
router.register(f"{API_URL_PREFIX}product/dashboard", ProductDashboardAPIViewSet)
router.register(f"{API_URL_PREFIX}product/cud", ProductCUDAPIViewSet)
router.register(f"{API_URL_PREFIX}variant/delete", VariantDeleteAPIView)

urlpatterns = [
    path(f"{API_URL_PREFIX}product/image/upload/", ProductImageUploadAPIView.as_view()),
    path("api/status-update/<str:model_name>/<int:pk>/", StatusFieldUpdateView.as_view()),
] + router.urls
