from django.db import models

from apps.access.models import User
from apps.common.models import COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG, COMMON_CHAR_FIELD_MAX_LENGTH, BaseModel
from apps.customer.config import CartItemTypeChoice
from apps.inventory.models import Combo, Product


class BrewMark(BaseModel):
    """
    Model to store BrewMark details.

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, user, product
        Datetime    - created, modified
    """

    type = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH, choices=CartItemTypeChoice.choices, default=CartItemTypeChoice.product
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    combo = models.ForeignKey(Combo, on_delete=models.CASCADE, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)

    class Meta:
        default_related_name = "related_brewmarks"
        unique_together = [("user", "product"), ("user", "combo")]
