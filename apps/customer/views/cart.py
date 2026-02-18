from django.db.models import Prefetch
from drf_spectacular.utils import extend_schema

from apps.access.config import UserTypeChoices
from apps.common.views import AppAPIView
from apps.customer.helpers import check_cart_current_stock
from apps.customer.models import Cart, CartItem
from apps.customer.serializers import BaseCartDetailSerializer, CartAddRemoveSerializer, CartDetailSerializer


class CartAddRemoveAPIViewSet(AppAPIView):
    """
    API view to handle adding and removing items from cart.
    """

    queryset = CartItem.objects.all()
    serializer_class = CartAddRemoveSerializer

    def get_queryset(self):
        """
        Get the queryset based on the user.
        """

        queryset = super().get_queryset()
        user = self.get_user()
        if user.user_type == UserTypeChoices.customer:
            return queryset.filter(cart__user=user)
        return queryset.none()

    @extend_schema(tags=["Cart"])
    def post(self, request, *args, **kwargs):
        """
        Create the cart item.
        """

        serializer = self.get_valid_serializer()
        serializer.save()
        return self.send_response({"message": ["Cart item updated successfully."]})


class CartDetailAPIView(AppAPIView):
    """
    API view to get cart details.
    """

    serializer_class = CartDetailSerializer

    @extend_schema(tags=["Cart"])
    def get(self, request, *args, **kwargs):
        """
        Get the cart details.
        """

        user = self.get_user()
        try:
            cart = (
                Cart.objects.select_related("coupon")
                .prefetch_related(
                    Prefetch(
                        "related_cart_items",
                        queryset=CartItem.objects.select_related("product__image", "variant", "combo__image").order_by(
                            "created_at"
                        ),
                    )
                )
                .get(user=user)
            )
        except Cart.DoesNotExist:
            cart = Cart.objects.create(user=user)
        return self.send_response(self.serializer_class(cart).data)


class BaseCartDetailAPIView(AppAPIView):
    """
    API view to get cart details.
    """

    serializer_class = BaseCartDetailSerializer

    @extend_schema(tags=["Cart"])
    def get(self, request, *args, **kwargs):
        """
        Get the cart details.
        """

        user = self.get_user()
        try:
            cart = Cart.objects.prefetch_related("related_cart_items").get(user=user)
        except Cart.DoesNotExist:
            cart = Cart.objects.create(user=user)
        return self.send_response(self.serializer_class(cart).data)


class CheckCartStockAPIView(AppAPIView):
    """API View For check current stock availability for the user"""

    @extend_schema(tags=["Cart"])
    def get(self, request, *args, **kwargs):
        """
        Get the User Cart
        """

        user = self.get_user()

        return self.send_response(check_cart_current_stock(user))
