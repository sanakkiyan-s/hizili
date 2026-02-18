from rest_framework import serializers

from apps.access.serializers import BaseUserDetailSerializer
from apps.common.serializers import AppReadOnlyModelSerializer, AppWriteOnlyModelSerializer, BaseIdentitySerializer
from apps.inventory.serializers import BaseProductSerializer
from apps.tealivery.config import (
    EmployeeCountChoices,
    EventCategoryChoices,
    SubscriptionFrequencyChoices,
    SubscriptionStatusChoices,
    TealiveryTypeChoices,
)
from apps.tealivery.models import TealiveryOrder, TealiveryOrderItem


class TealiveryOrderItemCUDSerializer(AppWriteOnlyModelSerializer):
    """
    Serializer class for Tealivery Order Items
    """

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = TealiveryOrderItem
        fields = ["product", "variant", "quantity"]


class TealiveryOrderCUDSerializer(AppWriteOnlyModelSerializer):
    """
    Serializer class for Tealivery Orders
    """

    order_items = TealiveryOrderItemCUDSerializer(many=True, write_only=True)
    frequency = serializers.CharField(required=False)
    status = serializers.CharField(required=False)
    date_from = serializers.CharField(required=False)
    date_to = serializers.CharField(required=False)
    no_of_employees = serializers.CharField(required=False)
    gst_number = serializers.CharField(required=False)
    order_is_opened = serializers.BooleanField(required=False)

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = TealiveryOrder
        fields = [
            "type",
            "user",
            "category",
            "status",
            "business_name",
            "frequency",
            "order_is_opened",
            "date_from",
            "date_to",
            "no_of_employees",
            "gst_number",
            "address",
            "description",
            "order_items",
        ]

    def validate(self, attrs):
        """Validate the fields based on type"""

        order_type = attrs.get("type")

        if order_type == TealiveryTypeChoices.event:
            self.validate_fields(attrs=attrs, field_names="no_of_employees")
            attrs["order_is_opened"] = True

        else:
            self.validate_fields(attrs=attrs, field_names=["frequency", "status", "date_from", "date_to"])

        return attrs

    def create(self, validated_data):
        """Create function for Tealivery Order and Order Items"""

        order_items_data = validated_data.pop("order_items")
        order = super().create(validated_data)

        # Create each order item individually
        for item_data in order_items_data:
            TealiveryOrderItem.objects.create(order=order, **item_data)

        return order

    def update(self, instance, validated_data):
        """Update function for Tealivery Order and Order Items"""

        order_items_data = validated_data.pop("order_items", None)
        instance = super().update(instance, validated_data)

        if order_items_data is not None:
            TealiveryOrderItem.objects.filter(order=instance).delete()
            for item_data in order_items_data:
                TealiveryOrderItem.objects.create(order=instance, **item_data)

        return instance

    def get_meta(self) -> dict:
        """Meta data for frontend"""

        return {
            "type": self.serialize_choices(TealiveryTypeChoices.values),
            "category": self.serialize_choices(EventCategoryChoices.values),
            "frequency": self.serialize_choices(SubscriptionFrequencyChoices.values),
            "no_of_employees": self.serialize_choices(EmployeeCountChoices.values),
            "status": self.serialize_choices(SubscriptionStatusChoices.values),
        }


class TealiveryOrderItemsDetailSerializer(AppReadOnlyModelSerializer):
    """Serializer class for Tealivery order item serializer"""

    product = BaseProductSerializer()
    variant = BaseIdentitySerializer()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = TealiveryOrderItem
        fields = ["id", "product", "variant", "quantity"]


class TealiveryOrderDetailSerializer(AppReadOnlyModelSerializer):
    """Serializer class for Tealivery Order Detail"""

    user = BaseUserDetailSerializer()
    order_items = TealiveryOrderItemsDetailSerializer(source="related_tealivery_order_items", many=True)

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = TealiveryOrder
        fields = [
            "id",
            "type",
            "user",
            "category",
            "order_is_opened",
            "business_name",
            "frequency",
            "status",
            "date_from",
            "date_to",
            "no_of_employees",
            "gst_number",
            "address",
            "description",
            "created_at",
            "order_items",
        ]


class TealiveryOrderListSerializer(AppReadOnlyModelSerializer):
    """Serializer class for Tealivery Order list"""

    user = BaseUserDetailSerializer()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = TealiveryOrder
        fields = ["id", "user", "order_is_opened", "business_name", "category", "frequency", "status", "created_at"]


class TealiveryOrderStatusUpdateSerializer(AppWriteOnlyModelSerializer):
    """Serializer class for Tealivery Status update"""

    status = serializers.CharField(required=False)
    order_is_opened = serializers.BooleanField(required=False)

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = TealiveryOrder
        fields = ["status", "order_is_opened"]
