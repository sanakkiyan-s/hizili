from django.db import models

from apps.access.models import User
from apps.common.models import COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG, COMMON_CHAR_FIELD_MAX_LENGTH, BaseModel
from apps.order.models import Payment


class Invoice(BaseModel):
    """
    Store detail for invoice

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, user, order, payment
        Datetime    - created, modified
        JSON        - payment_breakup
        Float       - paid_amount
        Char        - transaction_id, transaction_method
        Int         - month, year
        Datetime    - paid_on
    """

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    order = models.ForeignKey("order.Order", on_delete=models.CASCADE)
    payment_breakup = models.JSONField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    paid_amount = models.FloatField(default=0)
    transaction_id = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG
    )
    transaction_method = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG
    )
    month = models.PositiveIntegerField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    year = models.PositiveIntegerField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    paid_on = models.DateTimeField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    payment = models.ForeignKey(Payment, on_delete=models.CASCADE, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)

    class Meta:
        default_related_name = "related_invoices"

    def __str__(self):
        return f"{str(self.transaction_id)} - {self.user.name}"
