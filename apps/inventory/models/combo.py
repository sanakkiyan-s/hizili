from django.db import models

from apps.common.models import (
    COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    COMMON_CHAR_FIELD_MAX_LENGTH,
    BaseActiveModel,
    BaseFileUploadModel,
    BaseModel,
)
from apps.inventory.config import DiscountTypeChoices, ProductTypeChoices
from apps.inventory.models import Product, Variant


class ComboImage(BaseFileUploadModel):
    """Model for upload Combo imag.

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, deleted_by
        Datetime    - created, modified, deleted
        Boolean     - is_deleted
        FileField   - file
    """

    pass


class Combo(BaseActiveModel):
    """
    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, image
        Datetime    - created, modified
        Boolean     - is_active
        Char        - identity, discount_type
        Float       - discount_value

    """

    identity = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG, unique=True
    )
    image = models.ForeignKey(
        ComboImage,
        on_delete=models.SET_NULL,
        **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    )
    discount_type = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        choices=DiscountTypeChoices.values,
        default=DiscountTypeChoices.percentage,
    )
    discount_value = models.FloatField(default=0.0)
    rating = models.FloatField(default=0.0)
    num_ratings = models.PositiveIntegerField(default=0)

    @property
    def total_price(self) -> float:
        """
        Calculate the total price of all related combo items.

        This method iterates through all related `ComboItem` objects and sums up their prices.
        """

        return sum(item.price for item in self.related_comboitems.all())

    @property
    def discounted_price(self) -> float:
        """
        Calculate the discounted price for the combo.

        If the discount type is 'fixed', subtract the discount value from the total price of related combo items.
        If the discount type is 'percentage', apply the discount percentage to the total price of related combo items.

        Returns:
            float: The discounted price.
        """
        if self.discount_type == DiscountTypeChoices.flat:
            return max(self.total_price - self.discount_value, 0)
        return max(self.total_price * (1 - self.discount_value / 100), 0)

    @property
    def update_combo_rating(self, new_rating):
        # TODO: Check this is property...
        """
        Updates the product's rating and number of ratings.

        Args:
            new_rating: The new rating to include in the calculation.
        """

        self.num_ratings += 1
        self.rating = round((self.rating * (self.num_ratings - 1) + new_rating) / self.num_ratings, 1)
        self.save(update_fields=["num_ratings", "rating"])

    @property
    def combo_detail(self):
        """
        Generates a detailed string representation of the combo items associated with this instance.
        """

        return ", ".join(f"{item.quantity} {item.product.identity}" for item in self.related_comboitems.all())

    @property
    def type(self):
        """
        Determine the type of the combo based on the types of its associated products.
        """
        product_types = {item.product.type for item in self.related_comboitems.all()}
        if ProductTypeChoices.non_veg in product_types:
            return ProductTypeChoices.non_veg
        return ProductTypeChoices.veg

    def __str__(self):
        return self.identity


class ComboItem(BaseModel):
    """
    Model for store Combo Items
    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, combo, product, variant
        Datetime    - created, modified
        Integer     - quantity
    """

    combo = models.ForeignKey(Combo, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    variant = models.ForeignKey(Variant, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()

    @property
    def price(self) -> float:
        """
        Calculate the total price for the combo.

        This method computes the total price by multiplying the price of the variant
        by the quantity of the combo.

        Returns:
            float: The total price of the combo.
        """

        return self.variant.price * self.quantity

    class Meta:
        default_related_name = "related_comboitems"
        unique_together = ("combo", "product")

    def __str__(self):
        return f"{self.product}-{self.variant} x {self.quantity}"
