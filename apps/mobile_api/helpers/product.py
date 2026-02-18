from django.db.models import Case, IntegerField, Min, Prefetch, Value, When
from django.utils import timezone

from apps.customer.helpers import get_nearest_kitchen
from apps.customer.models import BrewMark, CartItem
from apps.inventory.models import Product, SpecialMenu, Variant
from apps.kitchen.config import KitchenInventoryUnitChoices
from apps.kitchen.models import KitchenInventory


def get_products_queryset_mobile_api(self):
    """
    Retrieves the latest 6 active products with related data.

    Returns:
        List of Product instances with preloaded relations.
    """

    user = self.get_user()
    user_kitchen = get_nearest_kitchen(user)
    today = timezone.localtime(timezone.now()).date()

    # Fetch products with related BrewMarks, CartItem for the logged-in user
    cart_items_prefetch = Prefetch(
        "related_cart_items",
        queryset=CartItem.objects.filter(cart__user=user).select_related("variant"),
        to_attr="user_cart_items",
    )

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

    brewmarks_prefetch = Prefetch(
        "related_brewmarks",
        queryset=BrewMark.objects.filter(user=user),
        to_attr="user_brewmarks",
    )

    # Annotate products with availability (1 if available, 0 otherwise)

    return (
        Product.objects.active()
        .annotate(
            min_price=Min("related_variants__price"),
            is_available=Case(
                When(
                    related_kitcheninventorys__kitchen=user_kitchen,
                    related_kitcheninventorys__is_available=True,
                    related_kitcheninventorys__available_quantity__gt=0,
                    then=Value(1),
                ),
                default=Value(0),
                output_field=IntegerField(),
            ),
        )
        .prefetch_related(
            Prefetch("related_variants", queryset=variant_qs, to_attr="prefetched_variants"),
            brewmarks_prefetch,
            cart_items_prefetch,
            kitcheninventory_prefetch,
            Prefetch(
                "related_variants__related_cart_items",
                queryset=CartItem.objects.filter(cart__user=user),
                to_attr="user_cart_items",
            ),
        )
        .select_related("image")
        .only("id", "identity", "image", "rating", "num_ratings")
        .order_by("-is_available", "created_at")
    )


def is_stock_available(product, user=None, variant=None, kitchen=None):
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

    kitchen = get_nearest_kitchen(user) if not kitchen else kitchen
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

    return _validate_inventory_quantity(inventory, variant if variant else product)


def _validate_inventory_quantity(inventory, item):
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
