from rest_framework import serializers

from apps.common.serializers import AppReadOnlyModelSerializer, AppWriteOnlyModelSerializer, BaseFileRetrieveSerializer
from apps.customer.config import CartItemTypeChoice
from apps.customer.models import BrewMark
from apps.inventory.models import Combo, Product


class BrewMarkCUDSerializer(AppWriteOnlyModelSerializer):
    """Serializer for BrewMark CUD"""

    type = serializers.ChoiceField(choices=CartItemTypeChoice.choices, default=CartItemTypeChoice.product)
    user = serializers.HiddenField(default=serializers.CurrentUserDefault())
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.active(), required=False, default=None)
    combo = serializers.PrimaryKeyRelatedField(queryset=Combo.objects.active(), required=False, default=None)

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = BrewMark
        fields = ["type", "user", "product", "combo"]

    def validate(self, attrs):
        """
        Validates the attributes provided for a cart item based on its type.
        """

        item_type = attrs.get("type")
        if item_type == CartItemTypeChoice.product:
            self.validate_fields(attrs=attrs, field_names="product")
        elif item_type == CartItemTypeChoice.combo:
            self.validate_fields(attrs=attrs, field_names="combo")

        if (
            item_type == CartItemTypeChoice.product
            and BrewMark.objects.filter(user=attrs["user"], product=attrs["product"]).exists()
        ):
            raise serializers.ValidationError({"product": "This product is already associated with the user."})
        elif (
            item_type == CartItemTypeChoice.combo
            and BrewMark.objects.filter(user=attrs["user"], combo=attrs["combo"]).exists()
        ):
            raise serializers.ValidationError({"combo": "This combo is already associated with the user."})
        return attrs


class BrewMarkProductDetailSerializer(AppReadOnlyModelSerializer):
    """Serializer class for detailed brewmark information"""

    category = serializers.CharField(source="category.identity")
    image = BaseFileRetrieveSerializer()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Product
        fields = ["id", "identity", "category", "image", "type"]


class BrewMarkComboDetailSerializer(AppReadOnlyModelSerializer):
    """Serializer class for detailed brewmark information"""

    image = BaseFileRetrieveSerializer()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Combo
        fields = ["id", "identity", "image", "combo_detail"]


class BrewMarkListSerializer(AppReadOnlyModelSerializer):
    """Serializer class for listing BrewMarks"""

    product = BrewMarkProductDetailSerializer()
    combo = BrewMarkComboDetailSerializer()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = BrewMark
        fields = ["id", "type", "user", "product", "combo"]
