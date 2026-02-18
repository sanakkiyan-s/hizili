def get_user_completed_order_count(user):
    """
    Get the count of completed orders for a user.

    Args:
        user: User instance

    Returns:
        int: Number of completed orders
    """
    from apps.order.config import OrderStatusChoices
    from apps.order.models import Order

    return (
        Order.objects.filter(user=user)
        .exclude(order_status__in=[OrderStatusChoices.cancelled, OrderStatusChoices.payment_failed])
        .count()
    )


def is_user_eligible_for_first_three_orders(user):
    """
    Check if user is eligible for first 3 orders special pricing.

    Args:
        user: User instance

    Returns:
        bool: True if user has less than 3 completed orders
    """
    return get_user_completed_order_count(user) < 3


def check_cart_one_rs_eligible(cart):
    """
    Checks if the user's cart is eligible for the 'one rupee special' offer.
    - If the user is eligible for their first three orders, the function does nothing.
    - If not eligible and the cart's total price is less than 179, it removes the special item from the cart.
    """

    from apps.customer.config import CartItemTypeChoice
    from apps.inventory.config import CategoryLabelTypeChoices

    # Check if user is eligible for first three orders
    is_first_three_order = is_user_eligible_for_first_three_orders(cart.user)

    # Check if cart contains a product with is_on_rs_product=True and user is eligible for first three orders
    has_rs_product = cart.related_cart_items.filter(product__is_one_rs_product=True).exists()

    if has_rs_product and is_first_three_order:
        return

    # If not eligible, check cart value and remove special item if needed
    if cart.total_item_price <= 179:
        special_item = cart.related_cart_items.filter(
            type=CartItemTypeChoice.product, product__category__label=CategoryLabelTypeChoices.special
        ).first()
        if special_item:
            special_item.delete()
