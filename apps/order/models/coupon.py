from datetime import date

from django.db import models

from apps.common.models import (
    COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    COMMON_CHAR_FIELD_MAX_LENGTH,
    BaseActiveModel,
    BaseFileUploadModel,
)
from apps.customer.config import CartItemTypeChoice
from apps.inventory.config import DiscountTypeChoices
from apps.inventory.models import Category, SpecialMenu, SpecialMenuDate
from apps.order.config import CouponAppliedOnChoices, CouponUserTypeChoices, OrderStatusChoices


class CouponThumbnail(BaseFileUploadModel):
    """
    Coupon Thumbnail image.
    """

    pass


class Coupon(BaseActiveModel):
    """
    Model to create coupon details and values.

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid, coupon_code
        FK          - created_by, modified_by, thumbnail
        Datetime    - created, modified
        Boolean     - is_active, is_visible
        Text        - description
        choices     - discount_type, user_type, coupon_applied_on
        Float       - discount_value, min_transaction_amount, max_transaction_amount
        Date        - valid_from, valid_to
        M2M         - category
    """

    # Coupon Detail
    coupon_code = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, unique=True)
    description = models.TextField()
    thumbnail = models.ForeignKey(CouponThumbnail, on_delete=models.CASCADE, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)

    # Coupon Value & Validity
    discount_type = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        choices=DiscountTypeChoices.values,
        default=DiscountTypeChoices.percentage,
    )
    discount_value = models.FloatField()
    discount_amount_upto = models.FloatField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    min_transaction_amount = models.FloatField()
    max_transaction_amount = models.FloatField()

    # Validity Period
    valid_from = models.DateField()
    valid_to = models.DateField()

    # Applicable On
    user_type = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        choices=CouponUserTypeChoices.values,
        default=CouponUserTypeChoices.all_user,
    )
    coupon_applied_on = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        choices=CouponAppliedOnChoices.values,
        default=CouponAppliedOnChoices.order_item,
    )
    categories = models.ManyToManyField(Category, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)

    # Visibility
    is_visible = models.BooleanField(default=True)

    # usage
    is_limited_usage = models.BooleanField(default=False)
    usage_limit_count = models.PositiveIntegerField(default=0)

    class Meta:
        default_related_name = "related_coupons"

    def __str__(self):
        return self.coupon_code

    def get_is_validate_coupon_code(self, user, cart):
        """
        Validates whether the current coupon can be applied to the given user's cart.

        Validation checks:
        - Coupon is active and within the valid date range.
        - User type matches coupon's user eligibility.
        - If coupon is category-specific, only applicable items are considered for discount.
        - Transaction amount (total or filtered by category) meets min/max thresholds.

        Args:
            user: The user attempting to apply the coupon.
            cart: The user's cart containing items and related details.

        Returns:
            tuple: (is_valid (bool), message (str))
        """

        today = date.today()
        today_special = SpecialMenuDate.objects.get_or_none(menu_date=today)

        # 1. Coupon active date range
        if not self.is_active or not (self.valid_from <= today <= self.valid_to):
            return False, "Coupon is not currently active or valid."

        # 2. User type validation
        if self.user_type == CouponUserTypeChoices.existing_user and user.is_lead:
            return False, "Coupon is only for existing users."
        if self.user_type == CouponUserTypeChoices.new_user and not user.is_lead:
            return False, "Coupon is only for new users."

        # 3. Determine transaction amount
        if self.coupon_applied_on == CouponAppliedOnChoices.categories:
            category_ids = self.categories.values_list("id", flat=True)
            cart_items = cart.related_cart_items.filter(product__category_id__in=category_ids)
            if not cart_items.exists():
                return False, "Coupon is not applicable on the selected categories."
            transaction_amount = sum(
                item.total_price
                for item in cart_items
                if item.type != CartItemTypeChoice.combo
                and (
                    item.type == CartItemTypeChoice.product
                    and not SpecialMenu.objects.filter(
                        menu_date=today_special, product=item.product, variant=item.variant
                    ).exists()
                )
            )
        else:
            cart_items = cart.related_cart_items.all()
            transaction_amount = sum(
                item.total_price
                for item in cart_items
                if item.type != CartItemTypeChoice.combo
                and (
                    item.type == CartItemTypeChoice.product
                    and not SpecialMenu.objects.filter(
                        menu_date=today_special, product=item.product, variant=item.variant
                    ).exists()
                )
            )

        # 4. Transaction amount bounds
        if transaction_amount < self.min_transaction_amount:
            return False, f"Minimum transaction amount should be ₹{self.min_transaction_amount}."
        if transaction_amount > self.max_transaction_amount:
            return False, f"Maximum transaction amount should be ₹{self.max_transaction_amount}."

        # 5. Check user usage limit (if applicable)
        if self.is_limited_usage:
            used_count = (
                user.related_orders.filter(coupon=self)
                .exclude(order_status__in=[OrderStatusChoices.cancelled, OrderStatusChoices.payment_failed])
                .count()
            )
            if used_count >= self.usage_limit_count:
                return False, "You have used this coupon the maximum number of times allowed."

        return True, "Coupon is valid."
