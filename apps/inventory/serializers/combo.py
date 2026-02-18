from django.db.models import Avg, Sum
from django.utils import timezone
from rest_framework import serializers

from apps.common.mixins import LoggingMixin
from apps.common.serializers import AppReadOnlyModelSerializer, AppWriteOnlyModelSerializer, BaseFileRetrieveSerializer
from apps.common.validator import validate_percentage
from apps.customer.config import CartItemTypeChoice
from apps.inventory.config import DiscountTypeChoices
from apps.inventory.models import Combo, ComboImage, ComboItem, Product
from apps.inventory.serializers import BaseProductSerializer, BaseVariantSerializer
from apps.order.config import OrderStatusChoices


# Combo CUD
class ComboItemCUDSerializer(AppWriteOnlyModelSerializer):
    """CUD Serializer class for Combo Items"""

    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all())
    combo_id = serializers.PrimaryKeyRelatedField(queryset=ComboItem.objects.all(), required=False)

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = ComboItem
        fields = ["combo_id", "product", "variant", "quantity"]

    def validate(self, attrs):
        """
        Validates the provided attributes to ensure that if a variant is specified,
        it is associated with the given product.
        """

        product = attrs.get("product")
        variant = attrs.get("variant")

        if variant not in product.related_variants.all():
            raise serializers.ValidationError(
                {"variant": "Selected variant is not associated with the selected product"}
            )
        return attrs


class ComboCUDSerializer(AppWriteOnlyModelSerializer):
    """Serializer class for Combo CUD"""

    image = serializers.PrimaryKeyRelatedField(queryset=ComboImage.objects.all(), required=False)
    items = ComboItemCUDSerializer(many=True)

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = Combo
        fields = ["identity", "image", "discount_type", "discount_value", "items"]

    def validate(self, attrs):
        """
        Validates the discount type and value.
        Ensures percentage discounts are within the valid range.
        """
        discount_type = attrs.get("discount_type")
        discount_value = attrs.get("discount_value")

        if discount_type == DiscountTypeChoices.percentage:
            validate_percentage(discount_value)

        return attrs

    def create(self, validated_data):
        """
        Create a new Combo instance along with its associated ComboItem.
        """

        items_data = validated_data.pop("items", [])
        combo = super().create(validated_data)
        for item_data in items_data:
            item_data.pop("combo_id", None)
            if ComboItem.objects.filter(combo=combo, product=item_data.get("product")).exists():
                raise serializers.ValidationError(
                    {"detail": "A ComboItem with this combo and product already exists."}
                )
            instance = ComboItem.objects.create(combo=combo, **item_data)
            LoggingMixin.log_create(self, instance)
        LoggingMixin.log_create(self, combo)
        return combo

    def update(self, instance, validated_data):
        """
        - Updates the main instance with the provided validated data.
        """

        items_data = validated_data.pop("items", [])
        instance = super().update(instance, validated_data)

        existing_items = {item.id: item for item in instance.related_comboitems.all()}
        for item_data in items_data:
            combo_id = item_data.pop("combo_id", None)
            if combo_id and combo_id.id in existing_items:
                if (
                    ComboItem.objects.filter(combo=instance, product=item_data.get("product"))
                    .exclude(id=combo_id.id)
                    .exists()
                ):
                    raise serializers.ValidationError({"error": "This Product already exists in this combo"})
                old_instance = existing_items[combo_id.id]
                ComboItem.objects.filter(id=old_instance.id).update(**item_data)
                new_instance = ComboItem.objects.get(id=old_instance.id)
                LoggingMixin.log_update(self, old_instance, new_instance)
                existing_items.pop(combo_id.id)
            elif combo_id and combo_id.id not in existing_items:
                raise serializers.ValidationError({"error": "Given Id is not associated with this combo"})
            else:
                if ComboItem.objects.filter(combo=instance, product=item_data.get("product")).exists():
                    raise serializers.ValidationError(
                        {"detail": "A ComboItem with this combo and product already exists."}
                    )
                new_item = ComboItem.objects.create(combo=instance, **item_data)
                LoggingMixin.log_create(self, new_item)

        for remaining_item in existing_items.values():
            LoggingMixin.log_destroy(self, remaining_item)
            remaining_item.delete()

        return instance


# Combo List
class ComboItemListSerializer(AppReadOnlyModelSerializer):
    """List serializer for Combo Items"""

    product = BaseProductSerializer()
    variant = BaseVariantSerializer()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = ComboItem
        fields = ["id", "product", "variant", "quantity", "price"]


class ComboListSerializer(AppReadOnlyModelSerializer):
    """List Serializer for Combo"""

    no_of_products = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Combo
        fields = ["id", "identity", "no_of_products", "is_active", "created_at"]

    def get_no_of_products(self, obj):
        return obj.related_comboitems.filter().count()


# Combo Detail
class ComboDetailSerializer(AppReadOnlyModelSerializer):
    """Detail serializer for Combo"""

    image = BaseFileRetrieveSerializer()
    items = ComboItemListSerializer(many=True, source="related_comboitems")

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Combo
        fields = [
            "id",
            "is_active",
            "identity",
            "image",
            "items",
            "discount_type",
            "discount_value",
            "total_price",
            "discounted_price",
        ]


# Combo Dashboard
class ComboDashboardSerializer(AppReadOnlyModelSerializer):
    """
    Serializer class for Product Dashboard data.
    """

    total_sales = serializers.SerializerMethodField()
    avg_orders = serializers.SerializerMethodField()
    avg_quantity = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Combo
        fields = ["id", "identity", "total_sales", "avg_orders", "avg_quantity"]

    def get_total_sales(self, obj):
        """
        Calculate total sales for today from the OrderItem table.
        """

        today = timezone.localtime(timezone.now())
        return (
            obj.related_order_items.filter(
                created_at__date=today.date(),
                type=CartItemTypeChoice.combo,
                order__order_status=OrderStatusChoices.delivered,
            ).count()
            or 0
        )

    def get_avg_orders(self, obj):
        """
        Calculate average sales for the current month from the OrderItem table.
        """

        today = timezone.localtime(timezone.now())
        monthly_sales = obj.related_order_items.filter(
            created_at__year=today.year,
            created_at__month=today.month,
            type=CartItemTypeChoice.combo,
            order__order_status=OrderStatusChoices.delivered,
        ).count()
        avg_order_per_day = monthly_sales / today.day
        return round(avg_order_per_day or 0, 2)

    def get_avg_quantity(self, obj):
        """
        Calculate average quantity bought per customer from the OrderItem table.
        """

        today = timezone.localtime(timezone.now())
        avg_quantity = (
            obj.related_order_items.filter(
                created_at__year=today.year,
                created_at__month=today.month,
                type=CartItemTypeChoice.combo,
                order__order_status=OrderStatusChoices.delivered,
            )
            .values("order__user_id")
            .annotate(total_quantity=Sum("quantity"))
            .aggregate(avg_quantity=Avg("total_quantity"))["avg_quantity"]
        )

        return round(avg_quantity or 0, 2)
