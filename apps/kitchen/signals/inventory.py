from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from apps.inventory.models import Product
from apps.kitchen.models import Kitchen, KitchenInventory


@receiver(post_save, sender=Kitchen)
def create_kitchen_inventory(sender, instance, created, **kwargs):
    """
    Automatically create KitchenInventory  for a new Kitchen.
    """

    if not created:
        return

    kitchen_inventories = [
        KitchenInventory(kitchen=instance, product=product, is_available=False, available_quantity=0)
        for product in Product.objects.all()
    ]
    KitchenInventory.objects.bulk_create(kitchen_inventories)


@receiver(post_save, sender=Product)
def update_kitchen_inventory_on_product(sender, instance, created, **kwargs):
    """Create KitchenInventory  when a product is added."""

    if not created:
        return

    kitchen_inventories = [
        KitchenInventory(kitchen=kitchen, product=instance, is_available=False, available_quantity=0)
        for kitchen in Kitchen.objects.all()
    ]
    KitchenInventory.objects.bulk_create(kitchen_inventories)


@receiver(post_delete, sender=Product)
def remove_kitchen_inventory_on_product(sender, instance, **kwargs):
    """Delete KitchenInventory when a product is removed."""

    KitchenInventory.objects.filter(product=instance).delete()
