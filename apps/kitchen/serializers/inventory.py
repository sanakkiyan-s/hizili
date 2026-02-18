from rest_framework import serializers

from apps.common.serializers import AppReadOnlyModelSerializer, AppWriteOnlyModelSerializer
from apps.inventory.serializers import BaseProductSerializer
from apps.kitchen.models import KitchenInventory


class KitchenInventoryCUDSerializer(AppWriteOnlyModelSerializer):
    """Serializer for  Kitchen Inventory CUD"""

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = KitchenInventory
        fields = ["is_available", "available_quantity"]


class KitchenInventoryListSerializer(AppReadOnlyModelSerializer):
    "Serializer class for Kitchen Inventory List"

    product = BaseProductSerializer()
    available_quantity = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = KitchenInventory
        fields = ["id", "product", "unit", "is_available", "available_quantity"]

    def get_available_quantity(self, obj):
        value = getattr(obj, "available_quantity", None)
        return round(value, 2) if value is not None else None
