import logging

from django.db import transaction

from apps.kitchen.config import KitchenInventoryUnitChoices
from apps.kitchen.models import KitchenInventory, KitchenInventoryHistory

logger = logging.getLogger(__name__)


def process_inventory(order, ordered_kitchen, product, variant, ordered_quantity, revert):
    """
    Processes inventory adjustments for a specific product and variant in a kitchen.

    This function handles the inventory adjustment logic, including deducting or reverting
    inventory quantities based on the order details. It also manages unit conversions and
    ensures that inventory changes are recorded in the history.
    """

    unit_conversion = {
        KitchenInventoryUnitChoices.liter: 1000,
        KitchenInventoryUnitChoices.kilogram: 1000,
        KitchenInventoryUnitChoices.quantity: 1,
    }

    inventory = KitchenInventory.objects.select_for_update().filter(kitchen=ordered_kitchen, product=product).first()

    if not inventory:
        raise ValueError(f"No inventory found for product '{product}' in kitchen '{ordered_kitchen}'.")

    inv_unit_conversion = unit_conversion[inventory.unit]
    available_quantity_base = inventory.available_quantity * inv_unit_conversion

    if not revert and ordered_quantity > available_quantity_base:
        raise ValueError(f"Insufficient inventory for product '{product}' in kitchen '{ordered_kitchen}'.")

    if revert:
        # Revert inventory adjustment
        new_quantity_base = available_quantity_base + ordered_quantity
        history_entry = KitchenInventoryHistory.objects.filter(order=order, product=product, variant=variant).first()
        if history_entry:
            history_entry.delete()
    else:
        # Deduct inventory
        new_quantity_base = available_quantity_base - ordered_quantity
        KitchenInventoryHistory.objects.create(
            order=order,
            product=product,
            kitchen=ordered_kitchen,
            user=order.user,
            variant=variant,
            quantity=ordered_quantity,
        ).save()

    # Update inventory
    inventory.available_quantity = new_quantity_base / inv_unit_conversion
    inventory.save()


def update_inventory(order, revert=False):
    """
    Updates the inventory of a kitchen based on an order.
    This function adjusts the available quantity of inventory items in a kitchen
    based on the ordered items. It supports both decrementing inventory when an
    order is placed and reverting the inventory when an order is canceled.

    Args:
        order (Order): The order object containing the kitchen and related order items.
        revert (bool, optional): If True, the inventory adjustment is reversed (e.g.,
            for canceling an order). Defaults to False.
    Raises:
        ValueError: If no inventory is found for a product in the specified kitchen.
    """

    ordered_kitchen = order.kitchen
    ordered_items = order.related_order_items.all()

    with transaction.atomic():
        for item in ordered_items:
            if item.product and item.variant:
                product = item.product
                variant = item.variant
                ordered_quantity = variant.quantity * item.quantity
                try:
                    process_inventory(order, ordered_kitchen, product, variant, ordered_quantity, revert)
                except Exception as e:
                    logger.error(f"[Update Inventory] Error in Updating Inventory - {e}")
            if item.combo:
                for combo_item in item.combo.related_comboitems.all():
                    product = combo_item.product
                    variant = combo_item.variant
                    ordered_quantity = combo_item.variant.quantity * (combo_item.quantity * item.quantity)
                    try:
                        process_inventory(order, ordered_kitchen, product, variant, ordered_quantity, revert)
                    except Exception as e:
                        logger.error(f"[Update Inventory] Error in Updating Inventory - {e}")
