from django.db.models import Sum
from rest_framework import serializers

from apps.access.models import User
from apps.access.serializers import BaseUserDetailSerializer, BaseUserSerializer
from apps.common.serializers import AppReadOnlyModelSerializer


class CustomerListSerializer(BaseUserSerializer):
    """Serializer class for list the customers"""

    class Meta(BaseUserSerializer.Meta):
        model = BaseUserSerializer.Meta.model
        fields = BaseUserSerializer.Meta.fields + ["is_active", "l2c_converted_on", "coin"]


class CustomerDetailSerializer(BaseUserDetailSerializer):
    """Serializer class for detailed customer information"""

    class Meta(BaseUserDetailSerializer.Meta):
        model = BaseUserDetailSerializer.Meta.model
        fields = BaseUserDetailSerializer.Meta.fields + ["email", "is_active", "l2c_converted_on", "coin"]


class CustomerDashboardSerializer(AppReadOnlyModelSerializer):
    """
    Serializer for representing customer dashboard data.
    This serializer is used to provide a read-only representation of customer-related
    data, including the total number of brewmarks and the most ordered product.
    """

    total_brewmarks = serializers.SerializerMethodField()
    most_ordered = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = User
        fields = ["id", "name", "total_brewmarks", "most_ordered"]

    def get_total_brewmarks(self, obj):
        return obj.related_brewmarks.count()

    def get_most_ordered(self, obj):
        most_ordered_item = (
            obj.related_orders.prefetch_related("related_order_items")
            .values("related_order_items__product__identity")
            .annotate(total_quantity=Sum("related_order_items__quantity"))
            .order_by("-total_quantity")
            .first()
        )
        return most_ordered_item["related_order_items__product__identity"] if most_ordered_item else None
