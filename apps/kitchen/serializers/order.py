from rest_framework import serializers

from apps.common.serializers import AppWriteOnlyModelSerializer
from apps.order.config import KitchenStatusChoices, OrderStatusChoices
from apps.order.models import Order


# Order Status Update
class KitchenOrderStatusUpdateSerializer(AppWriteOnlyModelSerializer):
    """
    Serializer to handle kitchen status updates for an Order.

    This serializer allows updating the `kitchen_status` of an order,
    but enforces the following business rules:

    1. The current `kitchen_status` of the order must be `'waiting_for_acceptance'`.
    2. The new status must be `'preparing'`.

    If these conditions are not met, a validation error is raised.
    On successful validation, it also updates the `order_status` to `'preparing'`.
    """

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = Order
        fields = ["kitchen_status"]

    def update(self, instance, validated_data):
        new_status = validated_data.get("kitchen_status")

        if (
            instance.kitchen_status == KitchenStatusChoices.waiting_for_acceptance
            and new_status != KitchenStatusChoices.preparing
        ):
            raise serializers.ValidationError({"kitchen_status": "Only status 'preparing' is allowed ."})
        if instance.kitchen_status == KitchenStatusChoices.preparing and new_status != KitchenStatusChoices.ready:
            raise serializers.ValidationError({"kitchen_status": "Only status 'ready' is allowed ."})
        if instance.kitchen_status == KitchenStatusChoices.ready:
            raise serializers.ValidationError(
                {"kitchen_status": "you're not allowed to change the status after ready"}
            )

        # Perform update
        if (
            instance.kitchen_status == KitchenStatusChoices.waiting_for_acceptance
            and new_status == KitchenStatusChoices.preparing
        ):
            instance.order_status = OrderStatusChoices.preparing

        instance.kitchen_status = new_status
        instance.save()
        return instance
