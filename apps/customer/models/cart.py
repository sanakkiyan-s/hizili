from django.db import models

from apps.access.models import User
from apps.common.models import COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG, COMMON_CHAR_FIELD_MAX_LENGTH, BaseModel
from apps.customer.config import CartItemTypeChoice
from apps.inventory.config import DiscountTypeChoices
from apps.inventory.models import AddOn, Combo, Product, Variant
from apps.order.config import CouponAppliedOnChoices
from apps.order.models import Coupon


class Cart(BaseModel):
    """
    Model to store Cart details.

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, user, coupon
        Datetime    - created, modified
    """

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    coupon = models.ForeignKey(Coupon, on_delete=models.SET_NULL, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)

    # coin
    is_coin_used = models.BooleanField(default=False)
    used_coins = models.PositiveBigIntegerField(default=0)

    class Meta:
        default_related_name = "related_carts"

    @property
    def gst(self):
        """
        Returns the GST percentage applied to the cart.

        Currently hardcoded to 18%. This can be customized in the future
        based on product or region.
        """
        if self.related_cart_items.all().exists():
            return 18
        return 0

    @property
    def gst_amount(self):
        """
        Calculates the GST amount on the total price of the cart.

        Formula: ((total_price - delivery_fee_if_free) * gst) / 100
        This excludes GST calculation for delivery fee if the cart qualifies for free delivery.
        """
        delivery_fee = self.delivery_fee if self.is_free_delivery else 0
        return ((self.total_price - delivery_fee) * self.gst) / 100

    @property
    def handling_fee(self):
        """
        Returns the handling fee applied to the cart.

        Currently hardcoded to 10. You can update this based on business logic.
        """
        return 0

    @property
    def processing_fee(self):
        """
        Returns the processing fee applied to the cart.

        Currently hardcoded to 10. Represents additional processing charges.
        """
        return 0

    @property
    def delivery_fee(self):
        """
        Returns the delivery fee for the cart.

        Special logic for ₹1 products:
        - If cart has ONLY ₹1 product(s): delivery fee = ₹20 (no free delivery)
        - If cart has ₹1 product(s) AND other normal products: standard delivery fee = ₹20
        - If cart has no ₹1 products: standard delivery fee = ₹20
        """
        if self.related_cart_items.all().exists():
            return 20
        return 0

    @property
    def is_free_delivery(self):
        """
        Determines if the cart qualifies for free delivery.

        Special logic for ₹1 products:
        - If user is in first 3 orders AND cart has ONLY ₹1 product(s): NO free delivery (₹20 fee)
        - If cart has ONLY ₹1 product(s) (regular users): NO free delivery (₹20 fee)
        - If cart has ₹1 product(s) AND other normal products: standard free delivery rules apply
        - If cart has no ₹1 products: standard free delivery rules apply
        """
        from apps.customer.helpers import is_user_eligible_for_first_three_orders

        first_three_order = is_user_eligible_for_first_three_orders(self.user)

        one_rs_items = self.related_cart_items.filter(type=CartItemTypeChoice.product, product__is_one_rs_product=True)
        if first_three_order and one_rs_items.exists() and self.related_cart_items.count() == one_rs_items.count():
            return False
        return True

    @property
    def total_item_price(self):
        """
        Calculates the total price of all items in the cart.

        This is the sum of total_price of all related cart items, without fees or taxes.
        """
        return sum(item.total_price for item in self.related_cart_items.all())

    @property
    def total_price(self):
        """
        Returns the subtotal for the cart before GST and discounts.

        This subtotal includes:
        - The sum of all cart item prices (`total_item_price`)
        - Handling fee (`handling_fee`)
        - Processing fee (`processing_fee`)
        - Delivery fee (`delivery_fee`), unless the cart qualifies for free delivery (`is_free_delivery`)

        Note:
            - GST and coupon discounts are not included in this amount.
            - If the cart qualifies for free delivery (`is_free_delivery`), the delivery fee is still included here.
              The delivery fee is subtracted later when calculating the final payable amount.

        Returns:
            float: The subtotal amount before GST and discounts.
        """
        return self.total_item_price + self.handling_fee + self.processing_fee + self.delivery_fee

    @property
    def coupon_discount_amount(self):
        """
        Returns the discount applied via the coupon.

        Handles both percentage and flat discount types and considers:
        - `discount_amount_upto` for percentage coupons.
        - Applicable categories if coupon is limited to them.
        """
        if not self.coupon:
            return 0

        transaction_amount = self.get_transaction_amount_for_coupon()
        if (
            transaction_amount < self.coupon.min_transaction_amount
            or transaction_amount > self.coupon.max_transaction_amount
        ):
            return 0

        if self.coupon.discount_type == DiscountTypeChoices.percentage:
            discount = (self.coupon.discount_value / 100) * transaction_amount
            if self.coupon.discount_amount_upto:
                discount = min(discount, self.coupon.discount_amount_upto)
        else:
            discount = self.coupon.discount_value

        return round(discount, 2)

    @property
    def actual_amount(self):
        """
        Returns the total amount before applying any discounts.

        This includes all item prices, handling, processing, delivery fees, and GST.
        Formula: total_price + gst_amount
        """
        return self.total_price + self.gst_amount

    @property
    def round_off(self):
        """
        Calculates the round-off amount for the payable amount.

        This is the difference between the actual payable amount and its rounded value.
        The round-off amount is added or subtracted to make the payable amount a whole number.

        Returns:
            float: The round-off amount.
        """
        payable_amount = self.payable_amount_without_round_off
        return -round(payable_amount - round(payable_amount), 2)

    @property
    def payable_amount_without_round_off(self):
        """
        Calculates the payable amount before applying the round-off adjustment.

        Formula:
            (total_price + gst_amount) - saved_amount

        Returns:
            float: The payable amount before round-off.
        """
        return round((self.total_price + self.gst_amount) - self.saved_amount, 2)

    @property
    def payable_amount(self):
        """
        Returns the final amount payable by the user.

        This includes:
        - All item prices
        - Handling, processing, and delivery fees
        - GST

        Subtracts:
        - Coupon discount (if any)
        - Delivery fee if the cart qualifies for free delivery

        Formula:
            payable_amount_without_round_off + round_off

        Returns:
            float: The final amount to be paid by the user.
        """
        return round(self.payable_amount_without_round_off)

    @property
    def saved_amount(self):
        """
        Calculates the total amount saved by the user on the cart.

        Savings include:
        - The discount amount applied via the coupon (if any).
        - The delivery fee, if the cart qualifies for free delivery.

        Returns:
            float: The total amount saved on the cart.
        """
        return (
            self.coupon_discount_amount
            + (self.delivery_fee if self.is_free_delivery else 0)
            + (self.used_coins if self.is_coin_used else 0)
        )

    def get_transaction_amount_for_coupon(self):
        """
        Returns the transaction amount on which the coupon should be applied.

        If coupon is limited to specific categories, filters cart items accordingly.
        """

        if self.coupon.coupon_applied_on == CouponAppliedOnChoices.categories:
            applicable_category_ids = self.coupon.categories.values_list("id", flat=True)
            applicable_items = self.related_cart_items.filter(product__category_id__in=applicable_category_ids)
            return sum(item.total_price for item in applicable_items)
        return self.total_item_price

    def is_coupon_valid(self):
        """
        Checks whether the applied coupon is valid for this cart.

        This method verifies if a coupon is associated with the cart and,
        if present, calls the coupon's validation method using the current
        user and cart context.

        Returns:
            bool: True if the coupon is valid for this cart and user, False otherwise.
        """
        if not self.coupon:
            return False
        is_valid, _ = self.coupon.get_is_validate_coupon_code(self.user, self)
        return is_valid


class CartItem(BaseModel):
    """
    Model to store Cart Item details.

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, cart, product, variant
        Datetime    - created, modified
        Integer     - quantity
    """

    cart = models.ForeignKey(Cart, on_delete=models.CASCADE)
    type = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH, choices=CartItemTypeChoice.values, default=CartItemTypeChoice.product
    )
    combo = models.ForeignKey(Combo, on_delete=models.CASCADE, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    variant = models.ForeignKey(Variant, on_delete=models.CASCADE, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    addon = models.ForeignKey(AddOn, on_delete=models.CASCADE, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    quantity = models.PositiveIntegerField()

    class Meta:
        default_related_name = "related_cart_items"
        unique_together = ("cart", "product", "variant")

    @property
    def total_price(self):
        """
        Calculate the total price of the item in the cart.

        For product-type items, the total price is calculated as the quantity
        multiplied by the actual price of the product variant. For combo-type
        items, the total price is calculated as the quantity multiplied by the
        discounted price of the combo.

        Returns:
            float: The total price of the item in the cart.
        """

        item_price = round(
            self.quantity
            * (self.variant.actual_price if self.type == CartItemTypeChoice.product else self.combo.discounted_price),
            2,
        )

        if self.addon:
            item_price += round(self.addon.price, 2)

        return item_price

    def __str__(self):
        return f"{self.product.identity}"
