from django.conf import settings
from django.utils import timezone
from rest_framework import serializers

from apps.customer.config import CartItemTypeChoice
from apps.customer.helpers import get_nearest_kitchen, is_combo_stock_available, is_total_product_stock_available
from apps.customer.models import AddressBook, Cart
from apps.mobile_api.config import BannerTypeChoices
from apps.mobile_api.models import AppHomePageBanner
from apps.order.config import PaymentStatusChoices
from apps.order.helpers import validate_one_rupee_product_cart
from apps.order.models import Payment


class MakePaymentSerializer(serializers.Serializer):
    """
    Serializer to initiate a new payment order for the authenticated user's cart.
    """

    user = serializers.HiddenField(default=serializers.CurrentUserDefault())

    def validate(self, attrs):
        """
        Validates whether the user's cart has items, a selected address, and valid stock.

        Raises:
            serializers.ValidationError: If the cart is empty.
        """

        user = attrs["user"]

        # Check if cart has items
        cart = (
            Cart.objects.filter(user=user, related_cart_items__isnull=False)
            .prefetch_related("related_cart_items__variant", "related_cart_items__product")
            .first()
        )
        if not cart:
            raise serializers.ValidationError({"error": ["Cart is empty."]})

        # Check if selected address exists
        address = AddressBook.objects.filter(user=user, is_selected=True).exists()
        if not address:
            raise serializers.ValidationError({"error": ["Address not selected."]})

        kitchen = get_nearest_kitchen(user)

        if kitchen and not kitchen.is_open:
            raise serializers.ValidationError(
                {"error": ["The selected kitchen is currently offline. Please try again later."]}
            )

        if cart.payable_amount < 10:
            raise serializers.ValidationError({"error": ["Payable amount must be at least 10."]})

        # Validate stock for each item
        stock_checkers = {
            CartItemTypeChoice.product: lambda item: is_total_product_stock_available(
                item.product, user, item.variant
            ),
            CartItemTypeChoice.combo: lambda item: is_combo_stock_available(item.combo, user),
        }

        for item in cart.related_cart_items.all():
            if not stock_checkers[item.type](item):
                item_name = str(item.variant) if item.type == CartItemTypeChoice.product else str(item.combo)

                raise serializers.ValidationError({"error": [f"{item_name} is out of stock or insufficient "]})

        status, message = validate_one_rupee_product_cart(user)
        if not status:
            raise serializers.ValidationError({"error": message})

        return attrs

    def create(self, validated_data):
        """
        Creates a new Payment instance and generates a Razorpay order.

        Returns:
            dict: Razorpay order data along with the public API key.

        Raises:
            serializers.ValidationError: If payment has already been processed.
        """

        user = validated_data["user"]
        cart = Cart.objects.filter(user=user, related_cart_items__isnull=False).first()

        # Create a new payment record
        payment = Payment.objects.create(
            user=user,
            total_price=cart.payable_amount,
            month=timezone.localtime(timezone.now()).month,
            year=timezone.localtime(timezone.now()).year,
        )

        if payment.status == PaymentStatusChoices.success:
            raise serializers.ValidationError({"order": "PAYMENT_ALREADY_PROCESSED"})

        # Generate Razorpay order
        order_data = payment.get_payment_order_id()
        order_data["razorpay_key"] = settings.RAZORPAY_API_KEY
        app_logo = AppHomePageBanner.objects.filter(type=BannerTypeChoices.app_logo).first()
        order_data["app_logo"] = app_logo.image.get_file if app_logo and app_logo.image else None
        return order_data


class VerifyPaymentSerializer(serializers.Serializer):
    """
    Serializer to validate the data returned from Razorpay after a payment is completed.

    Fields:
        razorpay_order_id (str): The unique identifier for the Razorpay order.
        razorpay_payment_id (str): The unique identifier for the Razorpay payment transaction.
        razorpay_signature (str): The signature returned by Razorpay to verify payment authenticity.

    This serializer is used to verify the integrity and authenticity of the payment
    using Razorpay’s signature verification method.
    """

    razorpay_order_id = serializers.CharField()
    razorpay_payment_id = serializers.CharField()
    razorpay_signature = serializers.CharField()
