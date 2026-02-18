from django.contrib.contenttypes.models import ContentType
from django.db.models import Q
from rest_framework import serializers

from apps.access.config import UserTypeChoices
from apps.administration.models import Note, Ticket
from apps.common.serializers import AppReadOnlyModelSerializer, AppWriteOnlyModelSerializer
from apps.order.models import Order


class NoteCUDserializer(AppWriteOnlyModelSerializer):
    """
    NoteCUDserializer is a serializer for creating, updating, and deleting Note objects.
    Raises:
        - serializers.ValidationError: If the model_name is invalid, the object does not exist,
          or the user does not have the required permissions for a Ticket object.
    """

    model_name = serializers.CharField(write_only=True)
    id = serializers.IntegerField(write_only=True)

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = Note
        fields = ["model_name", "id", "message"]

    def validate(self, attrs):
        model_name = attrs.get("model_name")
        object_id = attrs.get("id")
        user = self.get_user()

        MODEL_MAP = {
            "ticket": Ticket,
            "order": Order,
        }

        model_class = MODEL_MAP.get(model_name, None)
        if not model_class:
            raise serializers.ValidationError({"model": "Invalid model name"})

        content_type = ContentType.objects.get_for_model(model_class)

        if not model_class.objects.filter(pk=object_id).exists():
            raise serializers.ValidationError({"id": "Object does not exist"})

        access_checks = {
            "ticket": lambda: Ticket.objects.filter(Q(assigned_to=user) | Q(recipient=user), id=object_id).exists(),
            "order": lambda: Order.objects.filter(Q(user=user) | Q(kitchen__kitchen_user=user), id=object_id).exists(),
        }

        if user.user_type != UserTypeChoices.admin:
            check = access_checks.get(model_name)
            if check and not check():
                raise serializers.ValidationError(f"You do not have permission to access this {model_name}.")

        attrs["content_type"] = content_type
        attrs["object_id"] = object_id
        attrs.pop("model_name", None)
        attrs.pop("id", None)
        return attrs


class NoteDetailSerializer(AppReadOnlyModelSerializer):
    """
    Serializer for detailed representation of the Note model.
    """

    user_type = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Note
        fields = ["id", "created_at", "message", "user_type"]

    def get_user_type(self, obj):
        """
        Retrieve the user type of the creator of the given object.
        """

        return obj.created_by.user_type if obj.created_by else None
