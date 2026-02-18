from django.db import models

from apps.access.models import User
from apps.common.models import BaseModel
from apps.inventory.config import UnitChoices
from apps.inventory.models import Product, Variant
from apps.kitchen.config import KitchenInventoryUnitChoices
from apps.kitchen.models import Kitchen


class KitchenInventory(BaseModel):
    """
    Model for managing stocks in a kitchen

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid,
        FK          - created_by, kitchen, product
        File        - file
        Datetime    - created, modified
        Boolean     - is_active, is_deleted, is_available
        Integer     - available_quantity
    """

    kitchen = models.ForeignKey(Kitchen, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    minimum_quantity = models.FloatField(default=0)
    is_available = models.BooleanField(default=False)
    available_quantity = models.FloatField(default=0)

    class Meta:
        default_related_name = "related_kitcheninventorys"
        unique_together = ("kitchen", "product")

    @property
    def unit(self):
        """Property Function for store unit based product unit"""

        if self.product.unit == UnitChoices.ml:
            return KitchenInventoryUnitChoices.liter
        elif self.product.unit == UnitChoices.g:
            return KitchenInventoryUnitChoices.kilogram
        else:
            return KitchenInventoryUnitChoices.quantity


class KitchenInventoryHistory(BaseModel):
    """
    Model for tracking inventory history in a kitchen

        ********************* Model Fields *********************
        PK          - id
        Unique      - uuid,
        FK          - created_by, kitchen, product, order, user, variant
        Datetime    - created, modified
        Boolean     - is_active, is_deleted, is_available
        Float       - quantity
    """

    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    kitchen = models.ForeignKey(Kitchen, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    order = models.ForeignKey("order.Order", on_delete=models.CASCADE)
    variant = models.ForeignKey(Variant, on_delete=models.CASCADE)
    quantity = models.FloatField(default=0)

    class Meta:
        default_related_name = "related_kitcheninventoryhistories"
