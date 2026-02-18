from django.contrib.contenttypes.models import ContentType
from django.db import models

from apps.access.models import User
from apps.administration.config import SystemLogActionChoice, SystemLogTypeChoices
from apps.common.models import COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG, COMMON_CHAR_FIELD_MAX_LENGTH, BaseModel


class SystemLog(BaseModel):
    """
    Model for store Loggings

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, user, content_type
        Datetime    - created, modified
        Char        - type, action
        Text        - object_repr, change_message
        Integer     - object_id
    """

    type = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, choices=SystemLogTypeChoices.values)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    object_repr = models.TextField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    action = models.CharField(max_length=10, choices=SystemLogActionChoice.values)
    change_message = models.TextField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)

    @property
    def message(self):
        """
        Generates a descriptive text for the system log entry based on the action performed.
        """

        object_name = self.object_repr or "an object"
        user_name = f"{self.user.user_type}({self.user.phone_number})" if self.user else "Someone"
        try:
            fields_changed = ", ".join(eval(self.change_message).keys())
        except Exception:
            fields_changed = ""

        if self.action == SystemLogActionChoice.updated or SystemLogActionChoice.changed:
            try:
                changes = eval(self.change_message)
                if self.action == SystemLogActionChoice.updated:
                    changes_str = ", ".join(field.replace("_", " ").capitalize() for field in changes.keys())
                elif self.action == SystemLogActionChoice.changed:
                    changes_str = "; ".join(
                        f"{field.replace('_', ' ').capitalize()} changed from '{change['from']}' to '{change['to']}'"
                        for field, change in changes.items()
                        if isinstance(change, dict) and "from" in change and "to" in change
                    )
                else:
                    changes_str = fields_changed
            except Exception:
                changes_str = fields_changed
            if self.content_type.model.lower() == "order":
                user_name = ""
            return f"{self.action.capitalize()} {object_name} by {user_name}: {changes_str}."
        else:
            return (
                f"{user_name} {self.action} {'new' if self.action == SystemLogActionChoice.created else ''} "
                f"{self.content_type.model.capitalize()} {object_name} instance"
            )
