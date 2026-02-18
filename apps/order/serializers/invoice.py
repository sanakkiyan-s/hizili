from rest_framework import serializers

from apps.access.serializers import BaseUserSerializer
from apps.common.serializers import AppReadOnlyModelSerializer, AppWriteOnlyModelSerializer
from apps.order.models import Invoice, Order


# Base Serializer
class BaseInvoiceSerializer(AppReadOnlyModelSerializer):
    """Base Serializer class for Invoice"""

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Invoice
        fields = ["id", "transaction_id", "transaction_method", "paid_on"]


# Invoice Create
class InvoiceCreateSerializer(AppWriteOnlyModelSerializer):
    """Create Invoice Serializer"""

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = Invoice
        fields = ["transaction_id", "transaction_method"]


# Invoice List
class OrderSerializer(AppReadOnlyModelSerializer):
    """Serializer for Order List"""

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Order
        fields = ["id", "payable_amount", "order_status", "kitchen_status", "delivery_partner_status", "created_at"]


class InvoiceListSerializer(BaseInvoiceSerializer):
    """List Serializer for Invoice"""

    user = BaseUserSerializer()
    order = OrderSerializer()
    file = serializers.SerializerMethodField()

    class Meta(BaseInvoiceSerializer.Meta):
        model = BaseInvoiceSerializer.Meta.model
        fields = BaseInvoiceSerializer.Meta.fields + [
            "user",
            "order",
            "paid_amount",
            "month",
            "year",
            "created_at",
            "file",
        ]

    def get_file(self, obj):
        return f"api/invoice/generate/{obj.order.id}/"
