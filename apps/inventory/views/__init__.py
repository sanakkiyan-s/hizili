# flake8: noqa
from .category import (
    CategoryCUDAPIViewSet,
    CommonCategoryListAPIViewSet,
    CategoryListAPIViewSet,
    CategoryDetailAPIView,
    CategoryImageUploadAPIView,
)
from .product import (
    ProductListAPIViewSet,
    ProductCUDAPIViewSet,
    ProductDetailAPIView,
    ProductImageUploadAPIView,
    VariantDeleteAPIView,
    ProductVariantListAPIViewSet,
    ProductDashboardAPIViewSet,
)
from .common import StatusFieldUpdateView
from .special_menu import (
    SpecialMenuCUDAPIViewSet,
    SpecialMenuListAPIViewSet,
    SpecialMenuDetailAPIViewSet,
    SpecialMenuDashboardAPIViewSet,
)
from .combo import (
    ComboCUDAPIViewSet,
    ComboDetailAPIViewSet,
    ComboListAPIViewSet,
    ComboImageUploadAPIView,
    ComboDashboardAPIViewSet,
)
from .addon import AddOnCUDAPIViewSet, AddOnListAPIViewSet, AddonImageUploadAPIView
