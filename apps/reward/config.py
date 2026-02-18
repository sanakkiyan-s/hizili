from djchoices import ChoiceItem, DjangoChoices


class LedgerTypeChoices(DjangoChoices):
    """Choices for Ledger Type"""

    credit = ChoiceItem("credit", "Credit")
    debit = ChoiceItem("debit", "Debit")


class LedgerTransactionChoices(DjangoChoices):
    """Choices for Ledger Transaction for"""

    order_bonus = ChoiceItem("order_bonus", "Order Bonus")
    referral_bonus = ChoiceItem("referral_bonus", "Referral Bonus")
    new_user_bonus = ChoiceItem("new_user_bonus", "New User Bonus")
    coin_used = ChoiceItem("coin_used", "Coin Used")
