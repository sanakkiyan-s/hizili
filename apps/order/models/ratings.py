from django.db import models

from apps.access.models import User
from apps.common.models import COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG, COMMON_CHAR_FIELD_MAX_LENGTH, BaseModel
from apps.customer.config import CartItemTypeChoice
from apps.inventory.models import Combo, Product
from apps.order.models import Order


class Ratings(BaseModel):
    """
    Rating model for product and order

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by,order
        Datetime    - created, modified
    """

    customer = models.ForeignKey(User, on_delete=models.CASCADE)
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    ratings = models.FloatField(default=0)
    review = models.TextField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)

    class Meta:
        default_related_name = "related_ratings"
        constraints = [
            models.UniqueConstraint(
                fields=["customer", "order"],
                name="unique_customer_order",
            )
        ]


class ProductRatings(BaseModel):
    """
    Rating model for product and order

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by,order_rating, product
        Datetime    - created, modified
    """

    order_rating = models.ForeignKey(Ratings, on_delete=models.CASCADE)
    item_type = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, choices=CartItemTypeChoice.values)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    combo = models.ForeignKey(Combo, on_delete=models.CASCADE, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    ratings = models.FloatField(default=0)

    class Meta:
        default_related_name = "related_product_ratings"
        constraints = [
            models.UniqueConstraint(fields=["order_rating", "product"], name="unique_customer_order_product"),
            models.UniqueConstraint(fields=["order_rating", "combo"], name="unique_customer_order_combo"),
        ]
