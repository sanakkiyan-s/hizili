from apps.customer.config import CartItemTypeChoice
from apps.customer.helpers import (
    clear_cart_data,
    get_nearest_kitchen,
    is_combo_stock_available,
    is_total_product_stock_available,
)
from apps.kitchen.models import KitchenInventory


def check_location_cart_stock(user):
    """
    - If the user is not provided or the user does not have a cart, the function exits early.
    - Retrieves all items in the user's cart, including related combo, product, and  variant details.
    - Iterates through the cart items and checks stock availability:
        - For combo items, it checks if the combo stock is available using `is_combo_stock_available`.
        - For product items, it checks if the total product stock is
          available using `is_total_product_stock_available`.
    - Collects the IDs of items that are out of stock and deletes them from the cart.
    """

    from apps.customer.models import Cart, CartItem

    if not user:
        return

    user_cart = Cart.objects.get_or_none(user=user)
    if not user_cart:
        return

    user_cart_items = user_cart.related_cart_items.select_related("combo", "product", "variant").all()
    items_to_delete = []

    for item in user_cart_items:
        if item.type == CartItemTypeChoice.combo and not is_combo_stock_available(item.combo, user):
            items_to_delete.append(item.id)
        elif item.type == CartItemTypeChoice.product and not is_total_product_stock_available(
            item.product, user, item.variant
        ):
            items_to_delete.append(item.id)

    if items_to_delete:
        CartItem.objects.filter(id__in=items_to_delete).delete()
        if not user_cart.related_cart_items.exists():
            clear_cart_data(user)


def check_cart_product_stock(kitchen, product, quantity):
    """
    Checks if the requested quantity of a product is available in the kitchen.
    """
    inventory = KitchenInventory.objects.get_or_none(kitchen=kitchen, product=product)
    if inventory and inventory.available_quantity is not None:
        return inventory.available_quantity >= quantity and inventory.is_available
    return False


def check_cart_combo_stock(kitchen, combo, quantity):
    """
    Checks if all items in the combo are available in the required quantities.
    The total required quantity of each combo item = combo quantity * item quantity
    """
    combo_items = combo.related_comboitems.all()
    product_availability = []

    for item in combo_items:
        total_required_qty = quantity * item.quantity
        product_availability.append(check_cart_product_stock(kitchen, item.product, total_required_qty))

    return all(product_availability)


def check_cart_current_stock(user):
    """
    Checks the availability of all items in the user's cart.
    Returns a dictionary of item IDs to availability status (True/False).
    """
    from apps.customer.models import Cart

    cart = Cart.objects.get_or_none(user=user)

    if not cart:
        return {}

    kitchen = get_nearest_kitchen(user)
    cart_items = cart.related_cart_items.all() if cart else []
    cart_stock = {}

    for item in cart_items:
        if item.type == CartItemTypeChoice.product:
            cart_stock[item.id] = check_cart_product_stock(kitchen, item.product, item.quantity)
        elif item.type == CartItemTypeChoice.combo:
            cart_stock[item.id] = check_cart_combo_stock(kitchen, item.combo, item.quantity)

    return cart_stock
