from django.db import models

from apps.access.models import User
from apps.common.models import COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG, COMMON_CHAR_FIELD_MAX_LENGTH, BaseModel
from apps.inventory.models import Product, Variant
from apps.tealivery.config import (
    EmployeeCountChoices,
    EventCategoryChoices,
    SubscriptionFrequencyChoices,
    SubscriptionStatusChoices,
    TealiveryTypeChoices,
)


class TealiveryOrder(BaseModel):
    """
    Model to store Order details.

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, user
        Datetime    - created, modified
        Choices     - type, category, frequency, status, no_of_employees,
    """

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    type = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, choices=TealiveryTypeChoices.values)
    order_is_opened = models.BooleanField(default=False)
    category = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, choices=EventCategoryChoices.values)
    business_name = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH)
    frequency = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        choices=SubscriptionFrequencyChoices.values,
        **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    )
    status = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        choices=SubscriptionStatusChoices.values,
        default=SubscriptionStatusChoices.yet_to_subscribe,
    )
    date_from = models.DateField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    date_to = models.DateField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    no_of_employees = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        choices=EmployeeCountChoices.values,
        **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    )
    gst_number = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    address = models.TextField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH)
    description = models.TextField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)

    class Meta:
        default_related_name = "related_tealivery_orders"

    def __str__(self):
        return f"{self.user.name} {self.id}"


class TealiveryOrderItem(BaseModel):
    """
    Model to store Order Item details for Tealivery.

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, order, product, variant
        Datetime    - created, modified
        Integer     - quantity
    """

    order = models.ForeignKey(TealiveryOrder, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    variant = models.ForeignKey(Variant, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()

    class Meta:
        default_related_name = "related_tealivery_order_items"
        unique_together = ("order", "product", "variant")

    def __str__(self):
        return f"{self.product.identity}"
