from functools import cached_property

from django.db import models
from django.utils import timezone

from apps.common.models import (
    COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    COMMON_CHAR_FIELD_MAX_LENGTH,
    BaseActiveModel,
    BaseFileUploadModel,
)
from apps.inventory.config import ProductTypeChoices, UnitChoices
from apps.inventory.models import Category


class ProductImage(BaseFileUploadModel):
    """
    Model for User Profile Picture.

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid,
        FK          - created_by
        File        - file
        Datetime    - created, modified
        Boolean     - is_active, is_deleted
    """

    pass


class Product(BaseActiveModel):
    """
    Model that store information relevant to the Product.

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - category,created_by, modified_by, deleted_by
        Datetime    - created, modified, deleted, paid_on
        Char        - identity, description
        Boolean     - is_variant_available
        Float       - rating
        Integer     - num_ratings
    """

    identity = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, unique=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    type = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH, choices=ProductTypeChoices.values, default=ProductTypeChoices.veg
    )
    image = models.ForeignKey(ProductImage, on_delete=models.SET_NULL, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    is_variant_available = models.BooleanField(default=False)
    unit = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, choices=UnitChoices.values)
    rating = models.FloatField(default=0.0)
    num_ratings = models.PositiveIntegerField(default=0)
    addons = models.ManyToManyField("inventory.AddOn", blank=True)
    is_one_rs_product = models.BooleanField(default=False)

    def __str__(self):
        return self.identity

    class Meta:
        default_related_name = "related_products"

    def update_product_rating(self, new_rating):
        """
        Updates the product's rating and number of ratings.

        Args:
            new_rating: The new rating to include in the calculation.
        """

        self.num_ratings += 1
        self.rating = round((self.rating * (self.num_ratings - 1) + new_rating) / self.num_ratings, 1)
        self.save(update_fields=["num_ratings", "rating"])


class Variant(BaseActiveModel):
    """
    Model for different types of Variant in product.

    ********************* Model Fields *********************
    PK          - id
    Unique      - uuid
    FK          - Product,created_by, modified_by
    Datetime    - created, modified
    Character   - identity, unit
    Integer     - quantity
    Decimal     - price
    """

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    )
    identity = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH)
    quantity = models.PositiveIntegerField(default=0)
    unit = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, choices=UnitChoices.values)
    price = models.FloatField(default=0)  # offered price of the product
    offer_price = models.FloatField(default=0)  # init price for original price of the product

    def __str__(self):
        return f"{self.product.identity} - {self.identity}"

    class Meta:
        constraints = [models.UniqueConstraint(fields=["product", "identity"], name="unique_identity_per_product")]
        default_related_name = "related_variants"
        ordering = ["quantity"]

    @cached_property
    def _today_discount_info(self):
        """
        Internal cached query to get today's active discount info for this variant.
        Avoids duplicate queries in `is_discount_available` and `discount`.
        """

        from apps.inventory.models import SpecialMenuDate

        return (
            SpecialMenuDate.objects.filter(
                is_active=True,
                menu_date=timezone.localtime(timezone.now()).date(),
                related_specialmenus__variant=self,
            )
            .values_list("related_specialmenus__discount", "related_specialmenus__discount_type")
            .first()
        )

    @property
    def is_discount_available(self) -> bool:
        """
        Check if a discount is available for the variant.
        """
        return bool(self._today_discount_info)

    @property
    def discount(self) -> dict:
        """
        Returns the discount percentage and type if available, otherwise 0 and None.
        """

        if self._today_discount_info:
            discount, discount_type = self._today_discount_info
            return {"discount": discount, "type": discount_type}
        return {"discount": 0, "type": None}

    @property
    def actual_price(self) -> float:
        """
        Returns the discounted price if a discount is available, otherwise the original price.
        """
        discount_data = self.discount
        if discount_data["discount"] <= 0:
            return self.offer_price if self.offer_price > 0 else self.price

        if discount_data["type"] == "percentage":
            return round(max(self.price * (1 - discount_data["discount"] / 100), 0), 2)

        return round(max(self.price - discount_data["discount"], 0), 2)
