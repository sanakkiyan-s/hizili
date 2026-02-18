from django.db import models

from apps.access.config import UserTypeChoices
from apps.access.models import User
from apps.administration.config import TicketStatusChoice, TicketTypeChoice
from apps.common.models import (
    COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    COMMON_CHAR_FIELD_MAX_LENGTH,
    BaseActiveModel,
    BaseFileUploadModel,
)


class TicketFile(BaseFileUploadModel):
    """Model for Ticket File Upload.

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, deleted_by
        Datetime    - created, modified, deleted
        Boolean     - is_deleted
        FileField   - file
    """

    pass


class Ticket(BaseActiveModel):

    """
    Model for Ticket

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, file, assigned_to, recipient, order
        Datetime    - created, modified
        Boolean     - is_active, is_order_related
        choice      - status
        Text        - description
    """

    status = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH, choices=TicketStatusChoice, default=TicketStatusChoice.open
    )
    type = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, choices=TicketTypeChoice)
    subject = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH)
    description = models.TextField()
    file = models.ForeignKey(TicketFile, on_delete=models.SET_NULL, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    assigned_to = models.ForeignKey(
        User, on_delete=models.SET_NULL, related_name="assigned_tickets", **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG
    )
    recipient = models.ForeignKey(User, on_delete=models.SET_NULL, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    recipient_type = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, choices=UserTypeChoices.values)
    order = models.ForeignKey("order.Order", on_delete=models.CASCADE, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    resolved_at = models.DateTimeField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)

    class Meta:
        default_related_name = "related_tickets"
