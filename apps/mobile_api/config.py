from djchoices import ChoiceItem, DjangoChoices


class BannerTypeChoices(DjangoChoices):
    """Choices for banner type."""

    top_banner = ChoiceItem("top_banner", "Top Banner")
    kitchen_offline_banner = ChoiceItem("kitchen_offline_banner", "Kitchen Offline Banner")
    new_user_top_banner = ChoiceItem("new_user_top_banner", "New User Top Banner")
    special_offers = ChoiceItem("special_offers", "Special Offers")
    referral = ChoiceItem("referral", "Referral")
    today_special_list = ChoiceItem("today_special_list", "Today Special List")
    app_logo = ChoiceItem("app_logo", "App Logo")


class SectionTypeChoices(DjangoChoices):
    """Choices for section type."""

    banner = ChoiceItem("banner", "Banner")
    card = ChoiceItem("card", "Card")
    category = ChoiceItem("category", "Category")


class CardTypeChoices(DjangoChoices):
    """Choices for card type."""

    normal = ChoiceItem("normal", "Normal")
    large = ChoiceItem("large", "Large")
    small = ChoiceItem("small", "Small")
