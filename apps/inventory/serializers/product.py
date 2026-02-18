from django.db.models import Avg, Sum
from django.utils import timezone
from rest_framework import serializers

from apps.common.mixins import LoggingMixin
from apps.common.serializers import (
    AppReadOnlyModelSerializer,
    AppWriteOnlyModelSerializer,
    BaseFileRetrieveSerializer,
    BaseIdentitySerializer,
)
from apps.customer.config import CartItemTypeChoice
from apps.inventory.config import CategoryLabelTypeChoices, ProductTypeChoices, UnitChoices
from apps.inventory.models import AddOn, Category, Product, Variant
from apps.inventory.serializers import BaseCategoryListSerializer
from apps.mobile_api.helpers import is_stock_available
from apps.order.config import OrderStatusChoices


# Base Serializer
class BaseVariantSerializer(AppReadOnlyModelSerializer):
    """
    Base Serializer for Variant.
    """

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Variant
        fields = ["id", "identity", "offer_price", "price", "is_discount_available", "discount", "actual_price"]


class BaseProductSerializer(AppReadOnlyModelSerializer):
    """Base serializer class for Product details"""

    image = BaseFileRetrieveSerializer()
    category = BaseIdentitySerializer()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Product
        fields = ["id", "category", "identity", "image", "type"]


# product CUD
class VariantCUDSerializer(AppWriteOnlyModelSerializer):
    """Serializer class for CUD Variant"""

    unit = serializers.ChoiceField(choices=UnitChoices.choices, required=False)
    variant_id = serializers.PrimaryKeyRelatedField(queryset=Variant.objects.all(), required=False)

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = Variant
        fields = ["variant_id", "identity", "quantity", "unit", "price", "offer_price"]


class ProductCUDSerializer(AppWriteOnlyModelSerializer):
    """Serializer for Product CUD"""

    category = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all())
    addons = serializers.PrimaryKeyRelatedField(
        queryset=AddOn.objects.all(), many=True, required=False, allow_null=True
    )
    variant = VariantCUDSerializer(many=True)
    rating = serializers.FloatField(min_value=0, max_value=5, required=False)

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = Product
        fields = [
            "identity",
            "category",
            "image",
            "unit",
            "is_variant_available",
            "variant",
            "rating",
            "num_ratings",
            "type",
            "addons",
            "is_one_rs_product",
        ]

    def validate_variant(self, variant):
        """Validate that variant field is a list of dictionaries."""

        if len(variant) == 0:
            raise serializers.ValidationError("Product should have at least one variant.")
        return variant

    def validate(self, attrs):
        """Validate that product and variant."""

        is_variant_available = attrs.get("is_variant_available")
        if not is_variant_available:
            variant_count = len(attrs.get("variant", []))
            if variant_count > 1:
                raise serializers.ValidationError({"variant": ["Product should have only one variant."]})

        # Ensure 'unit' is mandatory during creation
        if self.instance is None and not attrs.get("unit"):
            self.validate_fields(attrs=attrs, field_names="unit")

        # Check if the selected category is special before allowing is_one_rs_product change
        is_one_rs_product = attrs.get("is_one_rs_product", False)
        category = attrs.get("category")

        if is_one_rs_product:
            if not category or category.label == CategoryLabelTypeChoices.normal:
                raise serializers.ValidationError(
                    {
                        "is_one_rs_product": (
                            "You do not have permission to set this " "field unless the category is special."
                        )
                    }
                )

        return attrs

    def create(self, validated_data):
        """Create Product along with Variants"""

        variant_data = validated_data.pop("variant", [])
        product = Product.objects.create(**validated_data)
        for data in variant_data:
            if "variant_id" in data:
                data.pop("variant_id")
            data["unit"] = product.unit
            instance = Variant.objects.create(product=product, **data)
            LoggingMixin.log_create(self, instance)
        LoggingMixin.log_create(self, product)
        return product

    def update(self, instance, validated_data):
        """
        Update product and handle its variants:
        - Update product fields (except unit).
        - Update variants if 'update_id' is present.
        - Create new variants if 'update_id' is absent.
        - Delete variants not included in the update.
        """

        if "unit" in validated_data and validated_data["unit"] != instance.unit:
            raise serializers.ValidationError({"unit": ["You can't update product unit after product creation."]})

        variant_data = validated_data.pop("variant", [])
        existing_variants = {v.id: v for v in instance.related_variants.all()}
        updated_ids = set()

        for data in variant_data:
            update_id = data.pop("variant_id", None)
            identity = data.get("identity")
            # Update existing variant
            if update_id:
                if not Variant.objects.filter(product=instance, id=update_id.pk).exists():
                    raise serializers.ValidationError("This id is not associated with this product.")

                if Variant.objects.filter(product=instance, identity=identity).exclude(id=update_id.id).exists():
                    raise serializers.ValidationError({"error": f"Identity '{identity}' already exists."})

                original_variant = Variant.objects.get_or_none(pk=update_id.pk)

                for key, value in data.items():
                    if key != "update_id":
                        setattr(update_id, key, value)
                if original_variant and any(
                    getattr(original_variant, key) != getattr(update_id, key) for key in data if key != "update_id"
                ):
                    LoggingMixin.log_update(self, original_variant, update_id)
                update_id.save()
                updated_ids.add(update_id.id)

            # Create new variant
            else:
                if Variant.objects.filter(product=instance, identity=identity).exists():
                    raise serializers.ValidationError({"error": f"Identity '{identity}' already exists."})
                data["unit"] = instance.unit
                new_variant = Variant.objects.create(product=instance, **data)
                LoggingMixin.log_create(self, new_variant)

        # Delete any variants not in the updated list
        to_delete_ids = set(existing_variants.keys()) - updated_ids
        for delete_id in to_delete_ids:
            variant_to_delete = existing_variants[delete_id]
            LoggingMixin.log_destroy(self, variant_to_delete)
            variant_to_delete.delete()

        return super().update(instance, validated_data)

    def get_meta(self) -> dict:
        """Meta for CUD API."""

        return {
            "unit": self.serialize_choices(UnitChoices.values),
            "product_type": self.serialize_choices(ProductTypeChoices.values),
        }


# Variant List
class VariantListSerializer(BaseVariantSerializer):
    """Serializer class for list Variant"""

    is_available = serializers.SerializerMethodField()

    class Meta(BaseVariantSerializer.Meta):
        model = BaseVariantSerializer.Meta.model
        fields = BaseVariantSerializer.Meta.fields + ["quantity", "unit", "is_available"]

    def get_is_available(self, obj):
        """
        Determines if a product variant is available in stock for a specific kitchen.
        """

        kitchen = self.context.get("kitchen")
        return is_stock_available(product=obj.product, variant=obj, kitchen=kitchen) if kitchen else None


# Variant Delete
class VariantDeleteSerializer(AppWriteOnlyModelSerializer):
    """
    Serializer class for deleting a Variant associated with a Product.
    """

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = Variant
        fields = ["id"]


# Product List
class ProductListSerializer(AppReadOnlyModelSerializer):
    """Serializer class for listing products"""

    category = BaseCategoryListSerializer()
    variant_count = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Product
        fields = ["id", "identity", "category", "is_active", "created_at", "variant_count", "type"]

    def get_variant_count(self, obj):
        """Returns the number of variants."""

        return obj.related_variants.count()


# Product variant List
class ProductVariantListSerializer(AppReadOnlyModelSerializer):
    """Serializer class for Listing variants in product"""

    variant = VariantListSerializer(many=True, source="related_variants")

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Product
        fields = ["id", "identity", "category", "is_active", "variant", "type"]


# Product Detail
class ProductDetailSerializer(ProductListSerializer):
    """
    Serializer class for Detail view of product.
    Derived from ProductListSerializer.
    """

    image = BaseFileRetrieveSerializer()
    variant = VariantListSerializer(many=True, read_only=True, source="related_variants")

    class Meta(ProductListSerializer.Meta):
        model = ProductListSerializer.Meta.model
        fields = ProductListSerializer.Meta.fields + [
            "is_variant_available",
            "image",
            "variant",
            "rating",
            "num_ratings",
            "is_one_rs_product",
        ]


# Product Dashboard
class ProductDashboardSerializer(AppReadOnlyModelSerializer):
    """
    Serializer class for Product Dashboard data.
    """

    total_sales = serializers.SerializerMethodField()
    avg_orders = serializers.SerializerMethodField()
    avg_quantity = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Product
        fields = ["id", "identity", "total_sales", "avg_orders", "avg_quantity"]

    def get_total_sales(self, obj):
        """
        Calculate total sales for today from the Inventory history table.
        """

        today = timezone.localtime(timezone.now())
        return (
            obj.related_order_items.filter(
                created_at__date=today.date(),
                type=CartItemTypeChoice.product,
                order__order_status=OrderStatusChoices.delivered,
            ).count()
            or 0
        )

    def get_avg_orders(self, obj):
        """
        Calculate average sales for the current month from the Inventory history table.
        """

        today = timezone.localtime(timezone.now())
        monthly_sales = obj.related_order_items.filter(
            created_at__year=today.year,
            created_at__month=today.month,
            type=CartItemTypeChoice.product,
            order__order_status=OrderStatusChoices.delivered,
        ).count()
        avg_order_per_day = monthly_sales / today.day
        return round(avg_order_per_day or 0, 2)

    def get_avg_quantity(self, obj):
        """
        Calculate average quantity bought per unique customer from the Inventory history table.
        """
        today = timezone.localtime(timezone.now())
        avg_quantity = (
            obj.related_order_items.filter(
                created_at__year=today.year,
                created_at__month=today.month,
                type=CartItemTypeChoice.product,
                order__order_status=OrderStatusChoices.delivered,
            )
            .values("order__user_id")
            .annotate(total_quantity=Sum("quantity"))
            .aggregate(avg_quantity=Avg("total_quantity"))["avg_quantity"]
        )
        return round(avg_quantity or 0, 2)
