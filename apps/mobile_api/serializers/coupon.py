import re

from rest_framework import serializers

from apps.common.serializers import AppReadOnlyModelSerializer
from apps.order.models import Coupon


class AppCouponListSerializer(AppReadOnlyModelSerializer):
    """
    Serializer for listing coupons available in the app.
    """

    is_coupon_valid = serializers.SerializerMethodField()
    is_coupon_applied = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Coupon
        fields = [
            "id",
            "coupon_code",
            "description",
            "thumbnail",
            "discount_type",
            "discount_value",
            "discount_amount_upto",
            "min_transaction_amount",
            "max_transaction_amount",
            "valid_from",
            "valid_to",
            "user_type",
            "coupon_applied_on",
            "categories",
            "is_coupon_valid",
            "is_coupon_applied",
        ]

    def get_is_coupon_valid(self, obj):
        """
        Checks if the given coupon is valid for the current user's cart.

        Retrieves the user and their active cart (assumed as the first related cart),
        then calls the coupon's `get_is_validate_coupon_code` method to determine validity.

        Args:
            obj (Coupon): The coupon instance being serialized.

        Returns:
            dict: A dictionary with 'is_valid' (bool) and 'message' (str) indicating coupon validity and reason.
        """
        user = self.get_user()
        cart = getattr(user, "related_carts", None) if user else None
        if not cart:
            return False
        is_valid, message = obj.get_is_validate_coupon_code(user, cart)
        return {"is_valid": is_valid, "message": message}

    def get_is_coupon_applied(self, obj):
        """
        Determines whether the given coupon is currently applied to the user's cart.

        Retrieves the user and their active cart (assumed as the first related cart),
        and checks if the coupon is applied in the cart's `coupon` field.

        Args:
            obj (Coupon): The coupon instance being serialized.

        Returns:
            bool: True if the coupon is applied to the user's cart, otherwise False.
        """
        user = self.get_user()
        cart = getattr(user, "related_carts", None) if user else None
        return cart.coupon == obj if cart else False


class ApplyCouponSerializer(serializers.Serializer):
    """
    Serializer to apply a coupon to the user's cart.

    It validates the coupon code and checks if it can be applied to the user's cart.
    """

    coupon_code = serializers.CharField(max_length=50, required=True, write_only=True)

    def validate_coupon_code(self, coupon_code):
        """
        Validates the coupon code format.

        The code must contain only capital letters and numbers, with no spaces or special characters.

        Args:
            coupon_code (str): The coupon code to validate.

        Returns:
            str: The validated coupon code.
        """

        pattern = r"^[A-Z0-9]+$"
        if not re.match(pattern, coupon_code):
            raise serializers.ValidationError(
                "Coupon code must contain only capital letters and numbers. No spaces or special characters."
            )
        return coupon_code
