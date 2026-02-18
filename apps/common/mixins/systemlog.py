import datetime
import json

from django.contrib.contenttypes.models import ContentType
from django.forms.models import model_to_dict

from apps.administration.config import SystemLogActionChoice, SystemLogTypeChoices
from apps.administration.models import SystemLog


class LoggingMixin:
    """
    Mixin to automatically log changes to SystemLog during form submission,
    with dynamic action type detection.
    """

    def log_create(self, instance):
        """
        Log object creation without overriding the default flow.
        """
        action = SystemLogActionChoice.created
        change_message = "Created object"

        if ContentType.objects.get_for_model(instance).model == "order":
            type = SystemLogTypeChoices.kitchen
            user_id = instance.user.id
        else:
            type = self.get_user().user_type
            user_id = self.get_user().id

        SystemLog.objects.create(
            type=type,
            user_id=user_id,
            content_type_id=ContentType.objects.get_for_model(instance).id,
            object_id=instance.pk,
            object_repr=str(instance),
            action=action,
            change_message=change_message,
        )

    def log_update(self, original, instance, action=None, exclude_fields=[]):
        """
        Log object updates without overriding the default flow.
        """

        action = action if action else SystemLogActionChoice.updated
        original_data = original if isinstance(original, dict) else model_to_dict(original)
        new_data = instance if isinstance(instance, dict) else model_to_dict(instance)

        try:
            json.dumps(original_data)
            json.dumps(new_data)
        except (TypeError, ValueError):
            return

        changes = {
            field: {"from": original_data[field], "to": new_data[field]}
            for field in original_data
            if original_data[field] != new_data[field]
            and field not in exclude_fields
            and not isinstance(original_data[field], datetime.datetime)
        }
        if changes:
            change_message = json.dumps(changes)
        else:
            return

        if ContentType.objects.get_for_model(instance).model == "order":
            type = SystemLogTypeChoices.kitchen
            user_id = None
        else:
            type = self.get_user().user_type
            user_id = self.get_user().id

        SystemLog.objects.create(
            type=type,
            user_id=user_id,
            content_type_id=ContentType.objects.get_for_model(instance).id,
            object_id=instance.pk,
            object_repr=str(instance),
            action=action,
            change_message=change_message,
        )

    def log_destroy(self, instance):
        """
        Log object deletions without overriding the default flow.
        """
        content_type = ContentType.objects.get_for_model(instance)

        SystemLog.objects.create(
            type=self.get_user().user_type,
            user_id=self.get_user().id,
            content_type_id=content_type.id,
            object_id=instance.pk,
            object_repr=str(instance),
            action=SystemLogActionChoice.deleted,
            change_message="Deleted object",
        )

    def perform_create(self, serializer):
        """
        Override perform_create to log create action automatically.
        """

        instance = serializer.save()
        self.log_create(instance)
        super().perform_create(serializer)

    def perform_update(self, serializer):
        """
        Override perform_update to log update action automatically.
        """

        original = self.get_object()
        instance = serializer.save()
        self.log_update(original, instance)
        super().perform_update(serializer)

    def perform_destroy(self, instance):
        """
        Override perform_destroy to log delete action automatically.
        """

        self.log_destroy(instance)
        super().perform_destroy(instance)
