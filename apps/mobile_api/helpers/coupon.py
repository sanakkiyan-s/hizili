from apps.inventory.config import DiscountTypeChoices
from apps.order.config import CouponAppliedOnChoices
from apps.order.models import Coupon


def apply_coupon_to_cart(user, coupon_code):
    """
    Applies a valid coupon to the user's cart and calculates the discount.

    Args:
        user (User): The user applying the coupon.
        coupon_code (str): The coupon code to be applied.

    Returns:
        tuple: (bool, str) indicating success status and a user-friendly message.

    Process:
        - Validates the coupon code.
        - Ensures the user has an active cart.
        - Checks if the coupon is valid for the user and cart.
        - Determines if the coupon applies to all items or specific categories.
        - Calculates the discount based on the coupon's type and limits.
        - Associates the coupon with the cart if all checks pass.
    """

    try:
        coupon = Coupon.objects.get(coupon_code=coupon_code, is_active=True)
    except Coupon.DoesNotExist:
        return False, "Invalid coupon code."

    if not (cart := user.related_carts):
        return False, "No cart found for user."

    is_valid, message = coupon.get_is_validate_coupon_code(user, cart)
    if not is_valid:
        return False, message

    # Apply discount
    if coupon.coupon_applied_on == CouponAppliedOnChoices.categories:
        category_ids = coupon.categories.values_list("id", flat=True)
        cart_items = cart.related_cart_items.filter(product__category_id__in=category_ids)
        if not cart_items.exists():
            return False, "Coupon is not applicable on the selected categories."
        transaction_amount = sum(item.total_price for item in cart_items)
    else:
        transaction_amount = cart.total_item_price or 0

    if coupon.discount_type == DiscountTypeChoices.percentage:
        discount = (coupon.discount_value / 100) * transaction_amount
        if coupon.discount_amount_upto:
            discount = min(discount, coupon.discount_amount_upto)
    else:
        discount = coupon.discount_value

        if (cart.total_item_price - discount) < 10:
            return False, "Minimum transaction amount should be greater than 10."

    cart.coupon = coupon
    cart.save()

    return True, f"Coupon applied successfully. You saved ₹{discount:.2f}."  # noqa E231
