from rest_framework import serializers

from apps.common.serializers import AppReadOnlyModelSerializer, AppWriteOnlyModelSerializer
from apps.customer.config import CartItemTypeChoice
from apps.inventory.models import Combo, Product
from apps.order.models import ProductRatings, Ratings


# Rating Create
class ProductRatingsCreateSerializer(AppWriteOnlyModelSerializer):
    """Serializer class for Product Ratings Create"""

    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all(), required=False)
    combo = serializers.PrimaryKeyRelatedField(queryset=Combo.objects.all(), required=False)
    ratings = serializers.IntegerField(min_value=1, max_value=5)

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = ProductRatings
        fields = ["item_type", "product", "combo", "ratings"]

    def validate(self, attrs):
        """
        Validates the input attributes for the serializer.
        """
        item_type = attrs.get("item_type", None)
        self.validate_fields(
            attrs=attrs, field_names=["product" if item_type == CartItemTypeChoice.product else "combo"]
        )
        return attrs


class RatingsCreateSerializer(AppWriteOnlyModelSerializer):
    """Serializer class for Ratings CUD"""

    customer = serializers.HiddenField(default=serializers.CurrentUserDefault())
    ratings = serializers.IntegerField(min_value=1, max_value=5)
    review = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    product_ratings = ProductRatingsCreateSerializer(many=True, required=False)

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = Ratings
        fields = ["customer", "order", "ratings", "review", "product_ratings"]

    def validate(self, attrs):
        """
        Validates the attributes provided for creating or updating a rating.
        This method performs the following validations:
        1. If the rating type is for a product:
            - Ensures the `product` field is provided.
            - Checks if the rated product exists in the related order items of the given order.
            - Ensures that a rating for the same product in the order does not already exist for the customer.
        2. If the rating type is not for a product:
            - Ensures that a rating for the given order does not already exist for the customer.
        Updates the product's rating and number of ratings:
        - Increments the `num_ratings` field of the product by 1.
        - Recalculates the product's average rating using the new rating provided.
        - Saves the updated `num_ratings` and `rating` fields to the database.
        """

        order = attrs.get("order")

        if order.user != attrs.get("customer"):
            raise serializers.ValidationError({"error": "This is not Your order to rate"})

        product_ratings = attrs.get("product_ratings", None)

        if product_ratings:
            for product_rating in product_ratings:
                if product_rating["item_type"] == CartItemTypeChoice.product:
                    product = product_rating["product"]

                    if not order or not order.related_order_items.filter(product=product).exists():
                        raise serializers.ValidationError({"product": "Rated product is not in the ordered list."})
                else:
                    combo = product_rating["combo"]
                    if not order or not order.related_order_items.filter(combo=combo).exists():
                        raise serializers.ValidationError({"product": "Rated combo is not in the ordered list."})

        if Ratings.objects.filter(customer=attrs.get("customer"), order=order).exists():
            raise serializers.ValidationError({"error": "You have already provided a rating for this order."})

        return attrs

    def create(self, validated_data):
        """
        - Creates a Ratings instance using the provided validated data.
        - Iterates over the "product_ratings" data to create associated ProductRatings
          instances.
        - Updates the product's rating for each ProductRatings instance created by
          calling the `update_product_rating` method on the product with the new rating.
        """

        item_ratings_data = validated_data.pop("product_ratings", [])
        order_ratings = Ratings.objects.create(**validated_data)

        for item_rating_data in item_ratings_data:
            ProductRatings.objects.create(order_rating=order_ratings, **item_rating_data)
            if item_rating_data.get("ratings", None):
                if item_rating_data.get("item_type") == CartItemTypeChoice.product:
                    item_rating_data.get("product").update_product_rating(new_rating=item_rating_data.get("ratings"))
                else:
                    item_rating_data.get("combo").update_combo_rating(new_rating=item_rating_data.get("ratings"))

        return order_ratings


class ProductRatingSerializer(AppReadOnlyModelSerializer):
    """Product Ratings Base Serializer"""

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = ProductRatings
        fields = ["id", "product", "combo", "ratings"]


# Rating List
class RatingsListSerializer(AppReadOnlyModelSerializer):
    """Serializer class for List Ratings"""

    item_ratings = ProductRatingSerializer(many=True, source="related_product_ratings")

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Ratings
        fields = ["id", "customer", "order", "ratings", "review", "item_ratings"]
