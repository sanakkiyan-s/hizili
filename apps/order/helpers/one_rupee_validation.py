from decimal import Decimal

from apps.customer.config import CartItemTypeChoice
from apps.customer.helpers import is_user_eligible_for_first_three_orders
from apps.inventory.config import CategoryLabelTypeChoices


def validate_one_rupee_product_cart(user):
    """
    Validates if the cart is valid according to one rupee product rules.

    This function should be called during payment processing to ensure
    the cart meets all validation requirements before order creation.

    Validation Rules:
    1. Products with is_one_rs_product=True:
       - First 3 orders: Can add without minimum cart value
       - After 3 orders: Need ₹179 minimum cart value
       - Only one such product allowed per cart

    2. Products with category label "special" and is_one_rs_product=False:
       - Always need ₹179 minimum cart value (regardless of order count)
       - Only one such product allowed per cart

    Args:
        user: User instance

    Returns:
        tuple: (is_valid: bool, error_message: str or None)
    """
    from apps.customer.models import Cart

    cart = Cart.objects.filter(user=user).first()

    if not cart or not cart.related_cart_items.exists():
        return True, None
    product_items = cart.related_cart_items.filter(type=CartItemTypeChoice.product)

    special_category_items = product_items.filter(product__category__label=CategoryLabelTypeChoices.special)

    if not special_category_items:
        return True, None

    is_first_three_orders = is_user_eligible_for_first_three_orders(user)
    if not is_first_three_orders:
        cart_value = cart.total_item_price
        if cart_value < Decimal("179"):
            return (
                False,
                (
                    "Cart value must be at least ₹179 to purchase ₹1 products. "
                    "Please remove the ₹1 product to proceed to payment."
                ),
            )

    if special_category_items.exists():
        if special_category_items.count() > 1:
            return False, "Only one special category product is allowed in the cart."

    return True, None
