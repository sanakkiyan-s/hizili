from apps.customer.helpers import get_nearest_kitchen
from apps.kitchen.config import KitchenInventoryUnitChoices


def is_total_product_stock_available(product, user, new_variant, kitchen=None):
    """
    Checks if total quantity (from cart + new variant) does not exceed available inventory.

    Args:
        product (Product): The product to check stock for.
        user (User): The user instance.
        new_variant (Variant): The variant being added.

    Returns:
        bool: True if enough stock, False otherwise.
    """
    from apps.customer.models import CartItem

    # Minimize redundant lookups
    if kitchen is None:
        kitchen = get_nearest_kitchen(user)
        if not kitchen:
            return False

    if not (kitchen.kitchen_user_id and kitchen.kitchen_user.is_active and kitchen.is_open):
        return False

    # Only select needed fields from DB
    inventory = product.related_kitcheninventorys.filter(kitchen=kitchen, is_available=True).first()

    if not inventory or not inventory.product.is_active or inventory.available_quantity <= 0:
        return False

    cart_items = (
        CartItem.objects.filter(cart__user=user, product=product)
        .select_related("variant")
        .only("quantity", "variant__quantity")
    )

    # Use generator expression for memory-efficient sum
    current_total_required = sum(item.quantity * item.variant.quantity for item in cart_items)

    # Handle unit conversion
    unit_multipliers = {
        KitchenInventoryUnitChoices.liter: 1000,
        KitchenInventoryUnitChoices.kilogram: 1000,
    }
    available = inventory.available_quantity * unit_multipliers.get(inventory.unit, 1)

    return available >= current_total_required


def is_combo_stock_available(combo, user, kitchen=None):
    """
    Checks if all products in a combo have sufficient stock available.
    Args:
        combo (Combo): The combo to check stock for.
        user (User): The user instance.
    Returns:
        bool: True if all products in the combo have enough stock, False otherwise.
    """

    return all(
        map(
            lambda combo_item: is_total_product_stock_available(
                product=combo_item.product, user=user, new_variant=combo_item.variant, kitchen=kitchen
            ),
            combo.related_comboitems.all(),
        )
    )


def clear_cart_data(user):
    """
    Reverts coins used in the cart back to the user if applicable.
    """
    cart = user.related_carts

    if cart:
        if cart.related_cart_items.exists():
            return

        if cart.used_coins > 0:
            user.coin += cart.used_coins
            cart.is_coin_used = False
            cart.used_coins = 0

        if cart.coupon:
            cart.coupon = None

        cart.save()
        user.save()
