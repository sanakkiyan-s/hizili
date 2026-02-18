from django.db.models import Min, Prefetch
from django.utils import timezone

from apps.customer.helpers import get_nearest_kitchen
from apps.inventory.models import Combo, ComboItem, Product, SpecialMenu, Variant
from apps.kitchen.config import KitchenInventoryUnitChoices
from apps.kitchen.models import KitchenInventory


def unauth_get_products_queryset_mobile_api(lat, long):
    """
    Retrieves the latest 6 active products with related data.

    Returns:
        List of Product instances with preloaded relations.
    """

    user_kitchen = get_nearest_kitchen(user=None, lat=lat, long=long)
    today = timezone.localtime(timezone.now()).date()

    special_menu_prefetch = Prefetch(
        "related_specialmenus",
        queryset=SpecialMenu.objects.filter(menu_date__menu_date=today, menu_date__is_active=True),
        to_attr="active_special_menus",
    )
    variant_qs = Variant.objects.prefetch_related(special_menu_prefetch)

    kitcheninventory_prefetch = Prefetch(
        "related_kitcheninventorys",
        queryset=KitchenInventory.objects.filter(kitchen=user_kitchen, is_available=True).select_related(
            "kitchen", "kitchen__kitchen_user"
        ),
        to_attr="prefetched_kitcheninventorys",
    )

    return (
        Product.objects.active()
        .annotate(min_price=Min("related_variants__price"))
        .prefetch_related(
            Prefetch("related_variants", queryset=variant_qs, to_attr="prefetched_variants"),
            kitcheninventory_prefetch,
        )
        .select_related("image")
        .only("id", "identity", "image", "rating", "num_ratings")
        .order_by("created_at")
    )


def unauth_is_stock_available(product, user=None, variant=None, kitchen=None, lat=None, long=None):
    """
    Check if the product (or specific variant) is available in stock for the nearest kitchen of the user.

    - For unit-based products (ml, g), converts inventory to ml/g and compares with variant quantity.
    - For other units, checks availability directly.

    Args:
        product (Product): The product instance.
        user (User): The user instance.
        variant (Variant, optional): The specific variant to check availability for.

    Returns:
        bool: True if available, False otherwise.
    """

    kitchen = get_nearest_kitchen(lat=lat, long=long) if not kitchen else kitchen
    if not kitchen:
        return False
    if not kitchen.kitchen_user.is_active or not kitchen.is_open:
        return False

    inventories = getattr(product, "prefetched_kitcheninventorys", [])
    if not inventories:
        inventories = product.related_kitcheninventorys.all()
    inventory = next((inv for inv in inventories if inv.kitchen_id == kitchen.id and inv.is_available), None)

    if not inventory or inventory.available_quantity <= 0:
        return False

    return _unauth_validate_inventory_quantity(inventory, variant if variant else product)


def _unauth_validate_inventory_quantity(inventory, item):
    """
    Internal method to compare inventory with variant or product based on unit.

    Args:
        inventory (KitchenInventory): The inventory object.
        item (Product or Variant): The product or variant to validate against.

    Returns:
        bool: True if sufficient quantity, False otherwise.
    """

    unit_conversion = {
        KitchenInventoryUnitChoices.liter: 1000,  # liters to ml
        KitchenInventoryUnitChoices.kilogram: 1000,  # kg to g
    }

    if inventory.unit in unit_conversion:
        if isinstance(item, Variant):
            required_qty = item.quantity
        else:
            variants = item.related_variants.all()
            if not variants.exists():
                return False
            required_qty = min(v.quantity for v in variants if v.quantity)

        conversion_factor = unit_conversion[inventory.unit]
        available_quantity = inventory.available_quantity * conversion_factor
        return available_quantity >= required_qty

    # For quantity-based items (e.g., pieces)
    return inventory.available_quantity >= 1


def unauth_get_combos_queryset_mobile_api():
    """
    Retrieves the latest 6 active combos with related data.

    Returns:
        List of Combo instances with preloaded relations.
    """

    # Fetch combos with related ComboItems and their products/variants
    combo_items_prefetch = Prefetch(
        "related_comboitems",
        queryset=ComboItem.objects.select_related("product", "variant"),
        to_attr="prefetched_comboitems",
    )

    # Step 3: Final queryset
    queryset = (
        Combo.objects.active().prefetch_related(combo_items_prefetch).select_related("image").order_by("created_at")
    )

    return queryset
