from django.db import models

from apps.access.models import User
from apps.common.models import COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG, COMMON_CHAR_FIELD_MAX_LENGTH, BaseModel
from apps.customer.config import CartItemTypeChoice
from apps.inventory.models import AddOn, Combo, Product, Variant
from apps.kitchen.models import Kitchen
from apps.order.config import DeliveryPartnerStatusChoices, KitchenStatusChoices, OrderStatusChoices
from apps.order.models import Coupon, Payment


class Order(BaseModel):
    """
    Model to store Order details.

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, user, kitchen
        Datetime    - created, modified, delivered_on
        Float       - handling_fee, processing_fee, delivery_fee, gst_amount,
                    total_item_price, total_price, payable_amount, saved_amount,
                    latitude, longitude
        Choices     - order_status, delivery_partner_status, kitchen_status
        Int         - gst
        Char        - label, map_address, name, house_no, building_block, landmark,
                    receiver_name, tracking_id, delivery_partner_name, delivery_partner_number
        URL         - tracking_url
    """

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    kitchen = models.ForeignKey(Kitchen, on_delete=models.CASCADE, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)

    # Status
    order_status = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        choices=OrderStatusChoices.values,
        default=OrderStatusChoices.order_placed,
    )
    delivery_partner_status = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        choices=DeliveryPartnerStatusChoices.values,
        default=DeliveryPartnerStatusChoices.assign_pending,
    )
    kitchen_status = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        choices=KitchenStatusChoices.values,
        default=KitchenStatusChoices.waiting_for_acceptance,
    )

    # Delivery Fee
    is_free_delivery = models.BooleanField(default=False)
    delivery_fee = models.FloatField(default=0)

    # Coupon
    coupon_discount_amount = models.FloatField(default=0)
    coupon_code = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    coupon = models.ForeignKey(Coupon, on_delete=models.SET_NULL, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)

    # GST
    gst = models.PositiveIntegerField(default=0)
    gst_amount = models.FloatField(default=0)

    # Payment
    handling_fee = models.FloatField(default=0)
    processing_fee = models.FloatField(default=0)
    total_item_price = models.FloatField(default=0)
    total_price = models.FloatField(default=0)
    round_off = models.FloatField(default=0)
    payable_amount = models.FloatField(default=0)
    actual_amount = models.FloatField(default=0)
    saved_amount = models.FloatField(default=0)
    payment = models.ForeignKey(Payment, on_delete=models.SET_NULL, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)

    # coin
    is_coin_used = models.BooleanField(default=False)
    used_coins = models.PositiveBigIntegerField(default=0)

    # Address
    label = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    map_address = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    name = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    house_no = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    building_block = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG
    )
    landmark = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    receiver_name = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    latitude = models.FloatField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    longitude = models.FloatField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    delivered_on = models.DateTimeField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)

    # uEngage Data
    tracking_id = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    tracking_url = models.URLField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    delivery_partner_name = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG
    )
    delivery_partner_number = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG
    )

    cancelled_at = models.DateTimeField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    cancellation_reason = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG
    )

    def __str__(self):
        return f"Order #{self.pk}"

    class Meta:
        default_related_name = "related_orders"

    @property
    def delivery_duration(self):
        """
        Calculate the delivery duration in minutes.
        Returns:
            int: The duration in minutes between the order creation time (`created_at`)
                 and the delivery time (`delivered_on`) if the order status is 'delivered'
                 and `delivered_on` is set.
            None: If the order status is not 'delivered' or `delivered_on` is not set.
        """

        if self.order_status == OrderStatusChoices.delivered and self.delivered_on:
            return int((self.delivered_on - self.created_at).total_seconds() / 60)
        return None


class OrderItem(BaseModel):
    """
    Model to store Order Item details.

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, order, product, variant
        Decimal     - price, total_price
        Int         - quantity
        Datetime    - created, modified
    """

    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    type = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        choices=CartItemTypeChoice.values,
        default=CartItemTypeChoice.product,
    )
    combo = models.ForeignKey(Combo, on_delete=models.CASCADE, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    combo_detail = models.JSONField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    variant = models.ForeignKey(Variant, on_delete=models.CASCADE, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    addons = models.ForeignKey(AddOn, on_delete=models.CASCADE, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    quantity = models.PositiveIntegerField()
    price = models.FloatField(default=0)  # without discount
    total_price = models.FloatField(default=0)  # with discount

    def __str__(self):
        return f"{self.product.identity} - {self.variant.identity}" if self.product and self.variant else ""

    class Meta:
        default_related_name = "related_order_items"

    def gst_amount(self):
        """
        Calculates the GST amount on the total price of the cart.

        Formula: (total_price * gst) / 100
        This is calculated *after* applying fees (handling, processing, delivery).
        """
        return (self.total_price * self.order.gst) / 100
