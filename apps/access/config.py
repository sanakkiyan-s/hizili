from djchoices import ChoiceItem, DjangoChoices


class UserTypeChoices(DjangoChoices):
    """Choices for user type."""

    admin = ChoiceItem("admin", "Admin")
    customer = ChoiceItem("customer", "Customer")
    delivery_partner = ChoiceItem("delivery_partner", "Delivery Partner")
    kitchen = ChoiceItem("kitchen", "Kitchen")


class LeadTypeChoice(DjangoChoices):
    "Choices for Lead Type"

    app_login = ChoiceItem("app_login", "App Login")
    offline_lead = ChoiceItem("offline_lead", "Offline Lead")
