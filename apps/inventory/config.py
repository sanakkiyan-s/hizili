from djchoices import ChoiceItem, DjangoChoices


class UnitChoices(DjangoChoices):
    """Choices for Product Unit"""

    ml = ChoiceItem("ml", "ML")
    g = ChoiceItem("g", "G")
    pieces = ChoiceItem("pcs", "Pieces")
    packs = ChoiceItem("packs", "Packs")
    bottles = ChoiceItem("bottles", "Bottles")
    serves = ChoiceItem("serves", "Serves")


class AvailabilityChoice(DjangoChoices):
    """Choice for Availability Choice"""

    product = ChoiceItem("product", "Product")
    variant = ChoiceItem("variant", "Variant")


class DiscountTypeChoices(DjangoChoices):
    """Choice for Discount Type for combo"""

    percentage = ChoiceItem("percentage", "Percentage")
    flat = ChoiceItem("flat", "Flat")


class ProductTypeChoices(DjangoChoices):
    """Choices for Product Type"""

    veg = ChoiceItem("veg", "Vegetarian")
    non_veg = ChoiceItem("non_veg", "Non-Vegetarian")


class CategoryLabelTypeChoices(DjangoChoices):
    """Choices for Category Type"""

    normal = ChoiceItem("normal", "Normal Category")
    special = ChoiceItem("special", "Special Category")
