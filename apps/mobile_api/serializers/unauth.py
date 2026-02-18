from rest_framework import serializers

from apps.common.helpers import get_file_field_url
from apps.common.serializers import AppReadOnlyModelSerializer, BaseFileRetrieveSerializer
from apps.customer.helpers import get_kitchen_open_status
from apps.inventory.models import AddOn, Category, Combo, Product, Variant
from apps.mobile_api.helpers import unauth_is_stock_available


class UnauthAppVariantListSerializer(AppReadOnlyModelSerializer):
    """Serializer class for listing variants"""

    price = serializers.FloatField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Variant
        fields = [
            "id",
            "identity",
            "quantity",
            "unit",
            "offer_price",
            "price",
            "is_discount_available",
            "discount",
            "actual_price",
        ]


class UnauthProductAddonsListSerializer(AppReadOnlyModelSerializer):
    image = BaseFileRetrieveSerializer()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = AddOn
        fields = ["id", "image", "identity", "price"]


class UnauthAppProductListSerializer(AppReadOnlyModelSerializer):
    """Serializer class for listing products"""

    image = serializers.SerializerMethodField()
    variant = serializers.SerializerMethodField()
    addons = serializers.SerializerMethodField()
    is_stock_available = serializers.SerializerMethodField()
    kitchen_is_open = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Product
        fields = [
            "id",
            "identity",
            "image",
            "is_variant_available",
            "variant",
            "rating",
            "num_ratings",
            "type",
            "addons",
            "is_stock_available",
            "kitchen_is_open",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def get_variant(self, obj):
        """
        Returns a list of variants for the product.
        """
        return UnauthAppVariantListSerializer(
            obj.related_variants.all(),
            many=True,
        ).data

    def get_addons(self, obj):
        """
        Returns a list of addons for the product.
        """
        return UnauthProductAddonsListSerializer(
            obj.addons.all(),
            many=True,
        ).data

    def get_image(self, obj):
        """
        Returns the absolute URL of the image field.
        """

        return get_file_field_url(obj, "image")

    def get_is_stock_available(self, obj) -> bool:
        """
        Return Boolean value based on stock availability
        """

        lat = float(self.get_request().query_params.get("latitude"))
        long = float(self.get_request().query_params.get("longitude"))
        return unauth_is_stock_available(obj, lat=lat, long=long)

    def get_kitchen_is_open(self, obj):
        """
        Returns whether the nearest kitchen is open.
        """
        lat = float(self.get_request().query_params.get("latitude"))
        long = float(self.get_request().query_params.get("longitude"))
        return get_kitchen_open_status(lat=lat, long=long)


class UnauthAppCategoryListSerializer(AppReadOnlyModelSerializer):
    """Serializer class for listing categories"""

    image = serializers.SerializerMethodField()
    url = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Category
        fields = ["id", "identity", "image", "url", "label"]

    def get_image(self, obj):
        """
        Returns the absolute URL of the image field.
        """

        return get_file_field_url(obj, "image")

    def get_url(self, obj):
        """
        Returns the deep link url.
        """

        url = None
        return url


class UnauthAppComboListSerializer(AppReadOnlyModelSerializer):
    """
    Serializer for listing combo details available in the app.
    """

    image = BaseFileRetrieveSerializer()
    is_stock_available = serializers.SerializerMethodField()
    kitchen_is_open = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Combo
        fields = [
            "id",
            "identity",
            "image",
            "combo_detail",
            "discount_type",
            "discount_value",
            "total_price",
            "discounted_price",
            "rating",
            "num_ratings",
            "type",
            "is_stock_available",
            "kitchen_is_open",
        ]

    def get_is_stock_available(self, obj) -> bool:
        """
        Return Boolean value based on stock availability
        """

        lat = float(self.get_request().query_params.get("latitude"))
        long = float(self.get_request().query_params.get("longitude"))

        combo_items = obj.related_comboitems.all()
        return all(unauth_is_stock_available(item.product, lat=lat, long=long) for item in combo_items)

    def get_kitchen_is_open(self, obj):
        """
        Returns whether the nearest kitchen is open.
        """
        lat = float(self.get_request().query_params.get("latitude"))
        long = float(self.get_request().query_params.get("longitude"))
        return get_kitchen_open_status(lat=lat, long=long)
