import re

from rest_framework import serializers

from apps.common.serializers import (
    AppReadOnlyModelSerializer,
    AppWriteOnlyModelSerializer,
    BaseFileRetrieveSerializer,
    BaseIdentitySerializer,
)
from apps.common.validator import validate_future_today_date, validate_percentage
from apps.inventory.config import DiscountTypeChoices
from apps.inventory.models import Category
from apps.order.config import CouponAppliedOnChoices, CouponUserTypeChoices
from apps.order.models import Coupon, CouponThumbnail


# Base Serializer
class BaseCouponSerializer(AppReadOnlyModelSerializer):
    """
    Base Serializer for Coupon objects.
    """

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Coupon
        fields = ["id", "coupon_code", "discount_value", "user_type", "coupon_applied_on", "created_at", "is_active"]


# Coupon Create
class CouponCUDSerializer(AppWriteOnlyModelSerializer):
    """
    Serializer for Creating, Updating, and Deleting Coupon objects.

    This serializer handles validation for different coupon configurations,
    including fixed and percentage-based discounts, applicable categories,
    transaction amount thresholds, and coupon validity period.
    """

    discount_value = serializers.FloatField(min_value=1)
    discount_amount_upto = serializers.FloatField(min_value=1, required=False, allow_null=True)
    min_transaction_amount = serializers.FloatField(min_value=1)
    valid_to = serializers.DateField(validators=[validate_future_today_date])
    categories = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all(), many=True, required=False)
    thumbnail = serializers.PrimaryKeyRelatedField(queryset=CouponThumbnail.objects.all(), required=False)
    is_visible = serializers.BooleanField(default=True)

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = Coupon
        fields = [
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
            "is_visible",
            "is_limited_usage",
            "usage_limit_count",
        ]

    def validate_coupon_code(self, coupon_code):
        """
        Validate that the coupon code contains only uppercase letters and numbers.

        Args:
            coupon_code (str): The coupon code to validate.

        Raises:
            ValidationError: If the code contains spaces or special characters.

        Returns:
            str: The validated coupon code.
        """

        pattern = r"^[A-Z0-9]+$"
        if not re.match(pattern, coupon_code):
            raise serializers.ValidationError(
                "Coupon code must contain only capital letters and numbers. No spaces or special characters."
            )
        return coupon_code

    def validate(self, attrs):
        """
        Object-level validation for:
        - Discount percentage range (1-100)
        - Fixed discount not exceeding min transaction amount
        - Valid transaction amount ordering
        - Valid date range
        - Category requirement based on usage scope

        Args:
            attrs (dict): Coupon data.

        Raises:
            ValidationError: If business rules are violated.

        Returns:
            dict: Validated data.
        """

        discount_type = attrs["discount_type"]
        discount_value = attrs["discount_value"]
        min_transaction = attrs["min_transaction_amount"]
        user_type = attrs.get("user_type", None)

        if discount_type == DiscountTypeChoices.percentage:
            self.validate_fields(attrs=attrs, field_names="discount_amount_upto")
            validate_percentage(discount_value)

            if (min_transaction - (min_transaction * discount_value / 100)) < 10:
                raise serializers.ValidationError(
                    {"discount_value": "Minimum payable amount cannot be less than 10 rupees"}
                )
        else:
            if discount_value > min_transaction:
                raise serializers.ValidationError(
                    {"discount_value": "Discount value cannot exceed minimum transaction amount."}
                )

            if (min_transaction - discount_value) < 10:
                raise serializers.ValidationError(
                    {"discount_value": "Minimum payable amount cannot be less than 10 rupees"}
                )

        if min_transaction > attrs["max_transaction_amount"]:
            raise serializers.ValidationError(
                {"min_transaction_amount": "Minimum transaction amount must be less than maximum transaction amount."}
            )

        if attrs["valid_from"] > attrs["valid_to"]:
            raise serializers.ValidationError({"valid_to": "Valid to must be less than validate from."})

        if attrs["coupon_applied_on"] == CouponAppliedOnChoices.categories:
            self.validate_fields(attrs=attrs, field_names="categories")

        if user_type == CouponUserTypeChoices.new_user and (
            attrs.get("is_limited_usage", None) or attrs.get("usage_limit_count", None)
        ):
            raise serializers.ValidationError({"error": "You can't set limited usage 'true' for new user."})

        if attrs.get("is_limited_usage", None) and attrs.get("usage_limit_count", None) < 0:
            self.validate_fields(attrs=attrs, field_names="usage_limit_count")

        return attrs

    def get_meta(self) -> dict:
        """Meta for CUD API."""

        return {
            "user_type": self.serialize_choices(CouponUserTypeChoices.values),
            "coupon_applied_on": self.serialize_choices(CouponAppliedOnChoices.values),
        }


# Coupon List
class CouponListSerializer(BaseCouponSerializer):
    """
    Serializer for listing Coupon objects.

    This read-only serializer is used for retrieving coupon details, typically
    in GET requests for listing or viewing individual coupon instances.
    """

    class Meta(BaseCouponSerializer.Meta):
        model = BaseCouponSerializer.Meta.model
        fields = BaseCouponSerializer.Meta.fields + ["valid_to", "discount_type"]


# Coupon Detail
class CouponDetailSerializer(BaseCouponSerializer):
    """
    Serializer for listing Coupon objects.

    This read-only serializer is used for retrieving coupon details, typically
    in GET requests for listing or viewing individual coupon instances.
    """

    thumbnail = BaseFileRetrieveSerializer()
    categories = BaseIdentitySerializer(many=True, read_only=True)

    class Meta(BaseCouponSerializer.Meta):
        model = BaseCouponSerializer.Meta.model
        fields = BaseCouponSerializer.Meta.fields + [
            "description",
            "thumbnail",
            "discount_type",
            "discount_amount_upto",
            "min_transaction_amount",
            "max_transaction_amount",
            "valid_from",
            "valid_to",
            "coupon_applied_on",
            "categories",
            "is_visible",
            "is_limited_usage",
            "usage_limit_count",
        ]
