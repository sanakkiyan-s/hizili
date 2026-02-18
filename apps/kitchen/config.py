from djchoices import ChoiceItem, DjangoChoices


class KitchenTypeChoices(DjangoChoices):
    """Choices for kitchen type"""

    own = ChoiceItem("own", "Own")
    franchise = ChoiceItem("franchise", "Franchise")


class KitchenInventoryUnitChoices(DjangoChoices):
    """Choices for Kitchen Inventory Unit"""

    liter = ChoiceItem("liter", "Liter")
    kilogram = ChoiceItem("kilogram", "Kilo Gram")
    quantity = ChoiceItem("quantity", "Quantity")
