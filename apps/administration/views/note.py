from django.contrib.contenttypes.models import ContentType
from django.db.models import Q
from django_filters import rest_framework as filters
from rest_framework.exceptions import ValidationError

from apps.access.config import UserTypeChoices
from apps.administration.models import Note, Ticket
from apps.administration.serializers import NoteCUDserializer, NoteDetailSerializer
from apps.common.views import AppModelCUDAPIViewSet, AppModelListAPIViewSet
from apps.order.models import Order


class NoteCUDAPIViewSet(AppModelCUDAPIViewSet):
    """
    API viewset for creating, updating, and deleting Note instances.
    """

    queryset = Note.objects.all()
    serializer_class = NoteCUDserializer


class NoteDetailFilter(filters.FilterSet):
    """
    NoteDetailFilter is a custom filter class used to filter Note objects based on
    a specified model name and object ID.
    """

    model = filters.CharFilter(method="filter_by_model")
    id = filters.NumberFilter(method="filter_by_model")

    class Meta:
        model = Note
        fields = []

    def filter_by_model(self, queryset, name, value):
        model_name = self.data.get("model")
        object_id = self.data.get("id")

        if not model_name or not object_id:
            return queryset.none()

        MODEL_MAP = {
            "ticket": Ticket,
            "order": Order,
        }

        model = MODEL_MAP.get(model_name, None)
        if not model:
            raise ValidationError({"model": "Invalid model name"})

        content_type = ContentType.objects.get_for_model(model)

        return queryset.filter(content_type=content_type, object_id=object_id)


class NoteDetailViewSet(AppModelListAPIViewSet):
    """
    NoteDetailViewSet is a viewset for retrieving detailed information about notes.
    """

    queryset = Note.objects.all()
    serializer_class = NoteDetailSerializer
    filterset_class = NoteDetailFilter

    def get_queryset(self):
        user = self.get_user()
        model_name = self.get_request().query_params.get("model")
        object_id = self.get_request().query_params.get("id")

        access_checks = {
            "ticket": lambda: Ticket.objects.filter(Q(assigned_to=user) | Q(recipient=user), id=object_id).exists(),
            "order": lambda: Order.objects.filter(Q(user=user) | Q(kitchen__kitchen_user=user), id=object_id).exists(),
        }

        if user.user_type != UserTypeChoices.admin:
            check = access_checks.get(model_name)
            if check and not check():
                raise ValidationError(f"You do not have permission to access this {model_name}.")

        return super().get_queryset()
