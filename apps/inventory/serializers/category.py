from rest_framework import serializers

from apps.common.serializers import AppReadOnlyModelSerializer, AppWriteOnlyModelSerializer, BaseFileRetrieveSerializer
from apps.inventory.config import CategoryLabelTypeChoices
from apps.inventory.models import Category


class CategoryCUDSerializer(AppWriteOnlyModelSerializer):
    """Serializer for Category CUD"""

    position = serializers.IntegerField(allow_null=True, required=False)

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = Category
        fields = ["identity", "image", "position", "label"]

    def validate_position(self, value):
        """Ensure the position is unique and positive."""
        if value is not None:
            if value <= 0:
                raise serializers.ValidationError("The position must be a positive integer.")
            if (
                Category.objects.filter(position=value)
                .exclude(id=self.instance.id if self.instance else None)
                .exists()
            ):
                raise serializers.ValidationError("The position must be unique.")
        return value

    def get_meta(self):
        return {"label": self.serialize_choices(CategoryLabelTypeChoices.values)}


class BaseCategoryListSerializer(AppReadOnlyModelSerializer):
    """
    Serializer for listing categories in a read-only format.
    """

    label_type = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Category
        fields = ["id", "identity", "label_type"]

    def get_label_type(self, obj):
        return obj.label


class CategoryListSerializer(AppReadOnlyModelSerializer):
    """Serializer class for listing categories"""

    image = BaseFileRetrieveSerializer()
    product_count = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Category
        fields = ["id", "identity", "image", "is_active", "product_count", "created_at", "position", "label"]

    def get_product_count(self, obj):
        """Returns the number of products in the category."""

        return obj.related_products.count()
