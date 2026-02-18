from django.db import models

from apps.access.models import User
from apps.common.models import COMMON_CHAR_FIELD_MAX_LENGTH, COMMON_NULLABLE_FIELD_CONFIG, BaseModel
from apps.order.models import Order
from apps.reward.config import LedgerTransactionChoices, LedgerTypeChoices


class CoinLedger(BaseModel):
    """
    Model for store Coin Ledger

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, user
        Datetime    - created, modified
        Character   - description, reference, type
        Decimal     - debit, credit
    """

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    type = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, choices=LedgerTypeChoices.values)
    transaction = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, choices=LedgerTransactionChoices.values)
    coin = models.PositiveIntegerField(default=0)
    order = models.ForeignKey(Order, on_delete=models.DO_NOTHING, **COMMON_NULLABLE_FIELD_CONFIG)

    def __str__(self):
        return f"{self.transaction} - {self.user}"

    def update_coin(self):
        """
        Updates the ledger with the specified amount, transaction, and type.
        """

        if self.coin <= 0:
            raise ValueError(f"{self.type.capitalize()} Coin must be positive.")

        if self.type == LedgerTypeChoices.debit and self.user.coin < self.coin:
            raise ValueError("Insufficient coins to debit.")

        self.user.coin += self.coin if self.type == LedgerTypeChoices.credit else -self.coin

        self.user.save()

    class Meta:
        default_related_name = "related_coin_ledgers"
