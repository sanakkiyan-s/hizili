from django.db import models

from apps.access.models import User
from apps.common.models import COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG, COMMON_CHAR_FIELD_MAX_LENGTH, BaseModel
from apps.order.config import PaymentStatusChoices
from apps.order.helpers import create_razorpay_payment_order, verify_razorpay_payment_completion


class Payment(BaseModel):
    """
    Model to store payment details.

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, user
        Datetime    - created, modified
        Decimal     - total_price
        Choices     - status
        Char        - order_id, payment_id, payment_method
        JSON        - order_data, payment_data, verification_data
        Int         - month, year
    """

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    total_price = models.FloatField(default=0)
    status = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        choices=PaymentStatusChoices.values,
        default=PaymentStatusChoices.on_process,
    )
    order_id = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    payment_id = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    payment_method = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG
    )
    order_data = models.JSONField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    payment_data = models.JSONField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    verification_data = models.JSONField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    month = models.PositiveIntegerField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    year = models.PositiveIntegerField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)

    class Meta:
        default_related_name = "related_payments"

    def __str__(self):
        return f"{str(self.order_id)} - {self.user.name}"

    def get_payment_order_id(self):
        """
        Create a Razorpay payment order and save order data.

        Returns:
            dict: The created Razorpay order data.
        """

        order_data = create_razorpay_payment_order(self.total_price, "INR", str(self.uuid))
        self.order_id = order_data["id"]
        self.order_data = order_data
        self.save()
        return order_data

    def verify_payment_completion(self, data):
        """
        Verify the Razorpay payment signature using the provided data.

        Args:
            data (dict): Dictionary containing Razorpay payment verification fields.

        Returns:
            bool: True if verification is successful; otherwise, raises an error.
        """

        return verify_razorpay_payment_completion(**data)

    def _update_payment_details(self, body, status):
        """
        Internal method to update payment details from webhook body.

        Args:
            body (dict): Webhook payload from Razorpay.
            status (str): Payment status to set (e.g., 'success', 'failed').
        """
        payment_entity = body["payload"]["payment"]["entity"]
        order_entity = body["payload"].get("order", {}).get("entity", {})

        self.order_data = order_entity or {}
        self.payment_data = payment_entity
        self.order_id = order_entity.get("id") or payment_entity.get("order_id")
        self.payment_id = payment_entity["id"]
        self.payment_method = payment_entity.get("method")
        self.verification_data = body
        self.status = status
        self.save()

    def handle_payment_success(self, body):
        """
        Handle and update model on successful Razorpay payment.

        Args:
            body (dict): Webhook payload received from Razorpay on success.
        """
        self._update_payment_details(body, PaymentStatusChoices.success)

    def handle_payment_failed(self, body):
        """
        Handle and update model on failed Razorpay payment.

        Args:
            body (dict): Webhook payload received from Razorpay on failure.
        """
        self._update_payment_details(body, PaymentStatusChoices.failed)
