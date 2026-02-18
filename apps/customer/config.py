from djchoices import ChoiceItem, DjangoChoices


class CartItemTypeChoice(DjangoChoices):
    """Choice for Cart Item Type"""

    product = ChoiceItem("product", "Product")
    combo = ChoiceItem("combo", "Combo")
