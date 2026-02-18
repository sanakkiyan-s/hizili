from djchoices import ChoiceItem, DjangoChoices


class TealiveryTypeChoices(DjangoChoices):
    """Choices for Type"""

    event = ChoiceItem("event", "Event")
    subscription_home = ChoiceItem("subscription_home", "Subscription - Home")
    subscription_office = ChoiceItem("subscription_office", "Subscription - Office")


class EventCategoryChoices(DjangoChoices):
    """Choices for Categories"""

    marriages = ChoiceItem("marriages", "Marriages")
    anniversaries = ChoiceItem("anniversaries", "Anniversaries")
    birthdays = ChoiceItem("birthdays", "Birthdays")
    corporate_gatherings = ChoiceItem("corporate gatherings", "Corporate Gatherings")
    proposals = ChoiceItem("proposals", "Proposals")
    others = ChoiceItem("others", "Others")


class SubscriptionFrequencyChoices(DjangoChoices):
    """Choices for Frequencies"""

    daily = ChoiceItem("daily", "Daily")
    weekly = ChoiceItem("weekly", "Weekly")
    monthly = ChoiceItem("monthly", "Monthly")


class SubscriptionStatusChoices(DjangoChoices):
    """Choices for Status"""

    subscribed = ChoiceItem("subscribed", "Subscribed")
    yet_to_subscribe = ChoiceItem("yet to subscribe", "Yet to Subscribe")
    in_progress = ChoiceItem("in progress", "In Progress")


class EmployeeCountChoices(DjangoChoices):
    """Choices for Employee Count"""

    ten_to_fifty = ChoiceItem("10-50", "10-50")
    fifty_to_hundred = ChoiceItem("50-100", "50-100")
    one_to_twohundred = ChoiceItem("100-200", "100-200")
    above_twohundred = ChoiceItem("above two hundred", "Above Two Hundred")
