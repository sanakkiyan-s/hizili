from django.utils import timezone
from rest_framework import serializers

from apps.access.config import UserTypeChoices
from apps.access.models import User
from apps.access.serializers import BaseUserDetailSerializer, BaseUserSerializer
from apps.administration.config import TicketStatusChoice, TicketTypeChoice
from apps.administration.models import Ticket, TicketFile
from apps.common.serializers import AppReadOnlyModelSerializer, AppWriteOnlyModelSerializer, BaseFileRetrieveSerializer
from apps.kitchen.models import Kitchen
from apps.order.models import Order
from apps.order.serializers import OrderDetailSerializer


class TicketCUDSerializer(AppWriteOnlyModelSerializer):
    """Serializer class for CUD Ticket"""

    status = serializers.ChoiceField(choices=TicketStatusChoice.choices, default=TicketStatusChoice.open)
    recipient_type = serializers.ChoiceField(choices=UserTypeChoices, required=False)
    file = serializers.PrimaryKeyRelatedField(queryset=TicketFile.objects.all(), required=False)
    recipient = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), default=None, required=False)
    assigned_to = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), required=False)
    order = serializers.PrimaryKeyRelatedField(queryset=Order.objects.all(), required=False)

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = Ticket
        fields = [
            "status",
            "type",
            "subject",
            "description",
            "file",
            "assigned_to",
            "recipient",
            "recipient_type",
            "order",
        ]

    def validate(self, attrs):
        """
        Validates the input data for the serializer.

        This method performs validation based on the user type and request type:
        - For create operations:
            - Admin users:
                - Ensures that "recipient" and "assigned_to" fields are provided.
            - Non-admin users:
                - Automatically sets the "recipient" field to the current user.
                - Sets the "recipient_type" field based on the user's type.
            - If the type is "order", ensures that the "order" field is provided.
        - For update operations:
            - If the user is not an admin, a validation error is raised.
            - Admin users can update but are restricted by user-specific logic.

        Note:
        - Admin users cannot update existing instances.

        Args:
            attrs (dict): The input data to be validated.

        Returns:
            dict: The validated data.

        Raises:
            serializers.ValidationError: If an admin user attempts to update.
        """

        user = self.get_user()
        if self.instance:
            if user.user_type != UserTypeChoices.admin:
                raise serializers.ValidationError({"error": "You have no permission to update."})
            return attrs

        if user.user_type == UserTypeChoices.admin:
            self.validate_fields(attrs=attrs, field_names=["recipient_type", "recipient", "assigned_to"])
        else:
            attrs["recipient"] = user
            attrs["recipient_type"] = user.user_type

        if attrs.get("type") == TicketTypeChoice.order:
            self.validate_fields(attrs=attrs, field_names=["order"])

        return attrs

    def validate_status(self, status):
        """
        Validates the status field to ensure proper transitions.
        """
        if self.instance:
            if self.instance.status == TicketStatusChoice.in_progress and status == TicketStatusChoice.open:
                raise serializers.ValidationError({"status": "Invalid status transition."})
            if self.instance.status == TicketStatusChoice.closed:
                raise serializers.ValidationError(
                    {"status": "Ticket is already closed. You cannot change the status."}
                )
        return status

    def get_meta(self) -> dict:
        """Meta for Ticket"""

        return {
            "recipient_type": self.serialize_choices(["customer", "kitchen"]),
            "status": self.serialize_choices(TicketStatusChoice.values),
        }

    def update(self, instance, validated_data):
        if validated_data.get("status") == TicketStatusChoice.closed:
            instance.resolved_at = timezone.now()
        return super().update(instance, validated_data)


class TicketListSerializer(AppReadOnlyModelSerializer):
    """Ticket List Serializer"""

    created_by = serializers.SerializerMethodField()
    recipient = BaseUserSerializer()
    assigned_to = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Ticket
        fields = [
            "id",
            "order",
            "subject",
            "assigned_to",
            "recipient",
            "type",
            "status",
            "created_by",
            "created_at",
            "resolved_at",
        ]

    def get_created_by(self, obj):
        return obj.created_by.user_type

    def get_assigned_to(self, obj):
        return obj.assigned_to.name if obj.assigned_to and obj.assigned_to.name else None


class TicketDetailSerializer(AppReadOnlyModelSerializer):
    """Serializer class for Ticket"""

    file = BaseFileRetrieveSerializer()
    order = OrderDetailSerializer(required=False, allow_null=True)
    recipient = BaseUserDetailSerializer()
    created_by = BaseUserDetailSerializer()
    assigned_to = BaseUserDetailSerializer()
    kitchen_id = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Ticket
        fields = [
            "id",
            "type",
            "subject",
            "description",
            "file",
            "order",
            "status",
            "created_at",
            "created_by",
            "assigned_to",
            "recipient",
            "kitchen_id",
            "resolved_at",
            "recipient_type",
        ]

    def get_kitchen_id(self, instance):
        """
        Retrieves the kitchen ID associated with the recipient of the given instance.
        """

        if instance.recipient and instance.recipient_type == UserTypeChoices.kitchen:
            kitchen = Kitchen.objects.get_or_none(kitchen_user=instance.recipient)
            return kitchen.id if kitchen else None
        return None


class TicketDashboardSerializer(AppReadOnlyModelSerializer):
    """
    TicketDashboardSerializer is a serializer class that provides a summary of ticket-related data
    for the dashboard.
    """

    active_tickets = serializers.SerializerMethodField()
    resolved_tickets = serializers.SerializerMethodField()
    avg_resolve_time = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Ticket
        fields = [
            "id",
            "active_tickets",
            "resolved_tickets",
            "avg_resolve_time",
        ]

    def get_active_tickets(self, obj):
        """
        Retrieves the count of active tickets with an "open" status.
        """

        user = self.get_user()
        recipient = self.get_request().query_params.get("recipient")

        if recipient:
            return self.Meta.model.objects.filter(status=TicketStatusChoice.open, recipient=recipient).count() or 0

        if user.user_type == UserTypeChoices.kitchen:
            return self.Meta.model.objects.filter(status=TicketStatusChoice.open, recipient=user).count() or 0

        return self.Meta.model.objects.filter(status=TicketStatusChoice.open).count() or 0

    def get_resolved_tickets(self, obj):
        """
        Retrieve the count of resolved tickets.
        """

        user = self.get_user()
        recipient = self.get_request().query_params.get("recipient")

        if recipient:
            return self.Meta.model.objects.filter(status=TicketStatusChoice.closed, recipient=recipient).count() or 0

        if user.user_type == UserTypeChoices.kitchen:
            return self.Meta.model.objects.filter(status=TicketStatusChoice.closed, recipient=user).count() or 0

        return self.Meta.model.objects.filter(status=TicketStatusChoice.closed).count() or 0

    def get_avg_resolve_time(self, obj):
        """
        Calculates the average resolution time for resolved tickets in hours.
        """

        user = self.get_user()
        if user.user_type == UserTypeChoices.admin:
            resolved_tickets = self.Meta.model.objects.filter(status=TicketStatusChoice.closed)
            if not resolved_tickets.exists():
                return 0

            total_time = (
                sum(
                    (ticket.resolved_at - ticket.created_at).total_seconds()
                    for ticket in resolved_tickets
                    if ticket.resolved_at is not None and ticket.created_at is not None
                )
                / 3600
            )
            return round(total_time / resolved_tickets.count(), 2)
        return 0
