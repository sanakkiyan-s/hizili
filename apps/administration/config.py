from djchoices import ChoiceItem, DjangoChoices


class ExportStatusChoices(DjangoChoices):
    """Choices for export status"""

    processing = ChoiceItem("processing", "Processing")
    completed = ChoiceItem("completed", "Completed")
    failed = ChoiceItem("failed", "Failed")


class ExportTypeChoices(DjangoChoices):
    """Choices for export type"""

    kitchen = ChoiceItem("kitchen", "Kitchen")


class UpdateStatusChoice(DjangoChoices):
    """Choices for Update Status"""

    processing = ChoiceItem("processing", "Processing")
    success = ChoiceItem("success", "Success")
    partially_success = ChoiceItem("partially_success", "Partially Success")
    failed = ChoiceItem("failed", "Failed")


class TicketStatusChoice(DjangoChoices):
    """Choices for Ticket Status"""

    open = ChoiceItem("open", "Open")
    in_progress = ChoiceItem("in_progress", "In Progress")
    closed = ChoiceItem("closed", "Closed")


class TicketTypeChoice(DjangoChoices):
    """Choices for Ticket Type"""

    order = ChoiceItem("order", "Order")
    general = ChoiceItem("general", "General")


class SystemLogTypeChoices(DjangoChoices):
    """Choices for Logging Type"""

    admin = ChoiceItem("admin", "Admin")
    kitchen = ChoiceItem("kitchen", "Kitchen")


class SystemLogActionChoice(DjangoChoices):
    """Choices for Logging Action"""

    created = ChoiceItem("created", "Created")
    updated = ChoiceItem("updated", "Updated")
    changed = ChoiceItem("changed", "Changed")
    deleted = ChoiceItem("deleted", "Deleted")
