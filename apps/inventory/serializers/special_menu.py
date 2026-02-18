from rest_framework import serializers

from apps.common.mixins import LoggingMixin
from apps.common.serializers import AppReadOnlyModelSerializer, AppWriteOnlyModelSerializer, BaseIdentitySerializer
from apps.common.validator import validate_future_today_date, validate_percentage
from apps.inventory.config import DiscountTypeChoices
from apps.inventory.models import SpecialMenu, SpecialMenuDate
from apps.inventory.serializers import BaseVariantSerializer
from apps.order.config import OrderStatusChoices
from apps.order.models import Order


# Special Menu CUD
class SpecialMenuItemsCUDSerializer(AppWriteOnlyModelSerializer):
    """
    Serializer for creating, updating, and deleting SpecialMenu instances.
    """

    specialmenu_id = serializers.PrimaryKeyRelatedField(queryset=SpecialMenu.objects.all(), required=False)

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = SpecialMenu
        fields = ["specialmenu_id", "product", "variant", "discount_type", "discount"]

    def validate(self, attrs):
        """
        Validates the discount type and value.
        Ensures percentage discounts are within the valid range.
        """
        discount_type = attrs.get("discount_type")
        discount = attrs.get("discount")
        product = attrs.get("product")
        variant = attrs.get("variant")

        if discount_type == DiscountTypeChoices.percentage:
            validate_percentage(discount)
        if discount_type == DiscountTypeChoices.flat and discount >= variant.price:
            raise serializers.ValidationError({"discount": "Discount value must not be greater than the price"})

        if variant and product and variant.product != product:
            raise serializers.ValidationError("The selected variant is not associated with the given product.")

        return attrs


class SpecialMenuCUDSerializer(AppWriteOnlyModelSerializer):
    """
    Serializer for creating multiple SpecialMenu instances for multiple dates.
    """

    dates = serializers.ListField(child=serializers.DateField(validators=[validate_future_today_date]))
    menus = SpecialMenuItemsCUDSerializer(many=True)

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = SpecialMenuDate
        fields = ["dates", "menus"]

    def validate_menus(self, menus):
        """Validate that menus field is a list of dictionaries."""

        if len(menus) == 0 and not self.instance:
            raise serializers.ValidationError("At least one menu item is required.")
        return menus

    def create(self, validated_data):
        """Create SpecialMenuDate along with SpecialMenu items."""

        dates = validated_data.pop("dates")
        menus = validated_data.pop("menus")

        created_dates = []
        for date in dates:
            special_menu_date, created = SpecialMenuDate.objects.get_or_create(menu_date=date)
            if created:
                LoggingMixin.log_create(self, special_menu_date)
            else:
                raise serializers.ValidationError({"error": f"{special_menu_date.menu_date} already exist"})

            created_dates.append(special_menu_date)

            for menu_data in menus:
                menu_data["menu_date"] = special_menu_date
                if not SpecialMenu.objects.filter(
                    menu_date=special_menu_date, product=menu_data["product"], variant=menu_data["variant"]
                ).exists():
                    item = SpecialMenu.objects.create(**menu_data)
                    LoggingMixin.log_create(self, item)
                else:
                    raise serializers.ValidationError(
                        {
                            "detail": f"A special menu with the {menu_data['product'].identity} "
                            f"{menu_data['variant']} already exists for {special_menu_date.menu_date}"
                        }
                    )

        if created_dates:
            return created_dates[0]
        raise serializers.ValidationError("No valid special menu dates were created.")

    def update(self, instance, validated_data):
        """
        Update SpecialMenuDate and its related SpecialMenu items.

        How it works:
            - Updates the SpecialMenuDate fields directly from validated_data.
            - Handles menus by categorizing them into existing, updated, and new menus.
            - Deletes any menus that are not updated or new.
        """

        menus_data = validated_data.pop("menus", None)
        if menus_data is not None:
            existing_menus = {menu.id: menu for menu in instance.related_specialmenus.all()}
            updated_keys = set()

            for menu_data in menus_data:
                exist_id = menu_data.pop("specialmenu_id", None)
                key = exist_id.id if exist_id else None
                if key and key in existing_menus:
                    menu_instance = existing_menus[key]
                    original_data = {field: getattr(existing_menus[key], field) for field in menu_data.keys()}
                    for field, value in menu_data.items():
                        setattr(menu_instance, field, value)
                    menu_instance.save()
                    LoggingMixin.log_update(self, original_data, menu_instance)
                    updated_keys.add(key)
                elif key and key not in existing_menus:
                    raise serializers.ValidationError("Given Id is not associated with this Date. ")
                else:
                    product = menu_data.get("product")
                    variant = menu_data.get("variant")
                    if SpecialMenu.objects.filter(menu_date=instance, product=product, variant=variant):
                        raise serializers.ValidationError(f"This {product} and {variant} already added to this date")
                    item = SpecialMenu.objects.create(menu_date=instance, **menu_data)
                    LoggingMixin.log_create(self, item)

            to_delete_keys = set(existing_menus.keys()) - updated_keys
            menus_to_delete = SpecialMenu.objects.filter(id__in=[existing_menus[key].id for key in to_delete_keys])
            for menu in menus_to_delete:
                LoggingMixin.log_destroy(self, menu)
            menus_to_delete.delete()

        return super().update(instance, validated_data)


# Special Menu List
class SpecialMenuListSerializer(AppReadOnlyModelSerializer):
    """
    Serializer for listing special menus.
    """

    product_count = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = SpecialMenuDate
        fields = ["id", "menu_date", "day_name", "product_count", "is_active", "created_at"]

    def get_product_count(self, obj):
        return SpecialMenu.objects.filter(menu_date=obj).count()


# Special Menu Detail
class SpecialMenuDateDetailSerializer(AppReadOnlyModelSerializer):
    """
    Serializer for representing detailed information about a special menu date.
    """

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = SpecialMenuDate
        fields = ["is_active", "menu_date", "day_name"]


class SpecialMenuDetailSerializer(AppReadOnlyModelSerializer):
    """
    Serializer for Detail Page of Special Menu
    """

    product = BaseIdentitySerializer()
    variant = BaseVariantSerializer()
    menu_date = SpecialMenuDateDetailSerializer()
    category = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = SpecialMenu
        fields = ["id", "menu_date", "category", "product", "variant", "discount_type", "discount", "discount_price"]

    def get_category(self, obj):
        return BaseIdentitySerializer(obj.product.category).data


# Special Menu Dashboard
class SpecialMenuDashboardSerializer(AppReadOnlyModelSerializer):
    """
    SpecialMenuDashboardSerializer is a serializer for representing the dashboard data of a special menu date.
    """

    total_sales = serializers.SerializerMethodField()
    revenue = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = SpecialMenuDate
        fields = ["id", "menu_date", "total_sales", "revenue"]

    def get_total_sales(self, obj):
        """
        Calculate the total number of delivered orders for a specific menu date
        """

        return Order.objects.filter(created_at=obj.menu_date, order_status=OrderStatusChoices.delivered).count()

    def get_revenue(self, obj):
        """
        Calculate the total revenue for delivered orders on a specific menu date.
        """

        return sum(
            Order.objects.filter(created_at=obj.menu_date, order_status=OrderStatusChoices.delivered).values(
                "total_item_price"
            )
        )
