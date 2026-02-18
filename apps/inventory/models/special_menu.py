from django.db import models

from apps.common.models import COMMON_CHAR_FIELD_MAX_LENGTH, BaseActiveModel, BaseModel
from apps.inventory.config import DiscountTypeChoices
from apps.inventory.models import Product, Variant


class SpecialMenuDate(BaseActiveModel):
    """
    Model for different types of Variant in product.

    ********************* Model Fields *********************
    PK          - id
    Unique      - uuid
    FK          - created_by, modified_by
    Datetime    - created, modified, date
    Float       - price
    """

    menu_date = models.DateField(unique=True)

    @property
    def day_name(self):
        "property that will return date week day name like sunday, monday.."

        return self.menu_date.strftime("%A")


class SpecialMenu(BaseModel):
    """
    Model for different types of Variant in product.

    ********************* Model Fields *********************
    PK          - id
    Unique      - uuid
    FK          - created_by, modified_by, product, variant
    Datetime    - created, modified, date
    Float       - price
    """

    menu_date = models.ForeignKey(SpecialMenuDate, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    variant = models.ForeignKey(Variant, on_delete=models.CASCADE)
    discount_type = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, choices=DiscountTypeChoices.values)
    discount = models.PositiveIntegerField(default=0)

    class Meta:
        default_related_name = "related_specialmenus"

    @property
    def discount_price(self):
        if self.discount <= 0:
            return self.variant.price

        if self.discount_type == DiscountTypeChoices.percentage:
            return max(self.variant.price * (1 - self.discount / 100), 0)

        return max(self.variant.price - self.discount, 0)
