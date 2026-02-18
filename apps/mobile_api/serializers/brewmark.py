from rest_framework import serializers

from apps.common.serializers import AppReadOnlyModelSerializer
from apps.customer.config import CartItemTypeChoice
from apps.customer.models import BrewMark
from apps.mobile_api.helpers import get_combos_queryset_mobile_api, get_products_queryset_mobile_api
from apps.mobile_api.serializers import AppComboListSerializer, AppProductListSerializer


class AppBrewMarkListSerializer(AppReadOnlyModelSerializer):
    """
    Serializer class for listing brewmarks with nested product/combo info.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._product_map = {p.id: p for p in get_products_queryset_mobile_api(self)}
        self._combo_map = {c.id: c for c in get_combos_queryset_mobile_api(self)}
        print("call")
        self.fields["product"] = serializers.SerializerMethodField()
        self.fields["combo"] = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = BrewMark
        fields = ["id", "type", "user", "product", "combo"]

    def get_product(self, obj):
        product = self._product_map.get(obj.product.id) if obj.type == CartItemTypeChoice.product else None
        if product:
            return AppProductListSerializer(product, context=self.context).data
        return None

    def get_combo(self, obj):
        combo = self._combo_map.get(obj.combo.id) if obj.type == CartItemTypeChoice.combo else None
        if combo:
            return AppComboListSerializer(combo, context=self.context).data
        return None
