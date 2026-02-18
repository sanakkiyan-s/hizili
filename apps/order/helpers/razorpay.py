import json

import razorpay
from django.conf import settings


def get_razorpay_client():
    """
    Returns an instance of the Razorpay client initialized with API credentials.

    Returns:
        razorpay.Client: Authenticated Razorpay client.
    """

    return razorpay.Client(auth=(settings.RAZORPAY_API_KEY, settings.RAZORPAY_SECRET_KEY))


def is_razorpay_payment_order_successful(order_id):
    """
    Returns if the razorpay payment order is successful or not. Payment order
    is basically the wrapper class which denote the amount to be paid.

    Args:
        order_id (str): Razorpay order ID.

    Returns:
        bool: True if the order status is 'paid', False otherwise.
    """

    order_response = get_razorpay_client().order.fetch(order_id=order_id)
    return order_response.get("status") in ["paid"]


def create_razorpay_payment_order(amount, currency, receipt):
    """
    Creates a Razorpay payment order to initialize the payment process.

    This should be called before initiating payment from the frontend/mobile app.

    Args:
        amount (float): Amount to be charged (in major currency unit, e.g., 500.00).
        currency (str): Currency code (e.g., 'INR').
        receipt (str): Unique identifier for the payment transaction.

    Returns:
        dict: Razorpay order object containing details like id, amount, status, etc.

    Reference:
        https://razorpay.com/docs/payment-gateway/server-integration/python/#step-2-integrate-orders-api
    """

    return get_razorpay_client().order.create(
        data={
            "amount": int(amount * 100),  # should be 50000 if 500 is the actual amount
            "currency": currency,
            "receipt": receipt,
        }
    )


def verify_razorpay_payment_completion(**kwargs):
    """
    Verifies the payment signature after Razorpay transaction completes.

    Should be used to confirm payment authenticity after the frontend returns
    a success response.

    Keyword Args:
        razorpay_order_id (str): Razorpay order ID.
        razorpay_payment_id (str): Razorpay payment ID.
        razorpay_signature (str): Signature returned from Razorpay.

    Returns:
        bool: True if the payment signature is valid, raises exception otherwise.
    """

    client = get_razorpay_client()
    return client.utility.verify_payment_signature(kwargs)


def validate_razorpay_webhook_signature(body, signature):
    """
    Validates the Razorpay webhook signature to ensure it is from Razorpay.

    Args:
        body (dict): Parsed JSON body of the webhook request.
        signature (str): Razorpay signature from the webhook headers.

    Returns:
        bool: True if signature is valid, raises exception otherwise.
    """

    client = get_razorpay_client()
    # raw webhook request body
    message = json.dumps(body, separators=(",", ":"))
    return client.utility.verify_webhook_signature(message, signature, settings.RAZORPAY_WEBHOOK_SECRET)
