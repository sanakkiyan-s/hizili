import json
import logging

from django.utils import timezone

from apps.common.views import AppAPIView, NonAuthenticatedAPIMixin
from apps.kitchen.helpers import update_inventory
from apps.notification.tasks import send_push_notification
from apps.order.config import OrderStatusChoices, PaymentStatusChoices
from apps.order.helpers import create_order_from_cart, validate_razorpay_webhook_signature
from apps.order.models import Invoice, Payment

logger = logging.getLogger(__name__)


class RazorpayWebhookAPIView(NonAuthenticatedAPIMixin, AppAPIView):
    """
    Handles Razorpay webhook events for order payments.

    This API view processes webhook events such as `order.paid` and `payment.failed` from Razorpay.
    It validates the webhook signature, updates the Payment model, manages user conversion,
    creates orders from the user's cart, updates inventory, and generates invoices as needed.

    Workflow:
    - Parse and validate the incoming webhook request.
    - On `order.paid`:
        - Mark payment as successful.
        - Convert user from lead to customer.
        - Create an order from the user's cart.
        - Update inventory.
        - Generate an invoice.
    - On `payment.failed`:
        - Mark payment as failed.
        - Create a cancelled order for record-keeping.
    - Returns a success response regardless of errors to acknowledge webhook receipt.
    """

    def post(self, request):
        """
        Handle POST request for Razorpay webhook events.
        """
        try:
            body = json.loads(request.body)
            signature = request.headers.get("X-Razorpay-Signature")

            if not validate_razorpay_webhook_signature(body, signature):
                logger.error("[Payment Webhook] Error: Signature mismatch.")
                return self.send_error_response(data={"error": "Signature mismatch"})

            if body["event"] == "order.paid":
                order_entity = body.get("payload", {}).get("order", {}).get("entity", {})
                order_id = order_entity.get("id")
                order = None

                if not order_id:
                    logger.error("[Payment Webhook] Error: Order ID not found in payload.")
                    return self.send_error_response(data={"error": "Order ID not found in payload."})

                payment = Payment.objects.get_or_none(order_id=order_id)
                if not payment:
                    logger.error("[Payment Webhook] Error: No matching payment found.")
                    return self.send_response(data={"detail": "No matching payment found."})

                # Handle payment success
                if payment.status == PaymentStatusChoices.on_process:
                    payment.handle_payment_success(body)
                    if payment.user.is_lead:
                        payment.user.convert_lead_to_customer()
                    order = create_order_from_cart(payment.user, payment)
                    if order.order_status == OrderStatusChoices.order_placed:
                        send_push_notification.delay(
                            order.user.id,
                            "Order Placed",
                            "Your order has been received! We'll start preparing it soon.",
                        )
                        update_inventory(order)
                    Invoice.objects.create(
                        user=order.user,
                        order=order,
                        paid_amount=payment.total_price,
                        transaction_id=payment.payment_id,
                        transaction_method=payment.payment_method,
                        month=payment.month,
                        year=payment.year,
                        paid_on=timezone.now(),
                        payment=payment,
                    )

            # Handle payment failure
            elif body["event"] == "payment.failed":
                order_entity = body.get("payload", {}).get("payment", {}).get("entity", {})
                order_id = order_entity.get("order_id")
                order = None

                if not order_id:
                    logger.error("[Payment Webhook] Error: Order ID not found in payload.")
                    return self.send_error_response(data={"error": "Order ID not found in payload."})

                payment = Payment.objects.get_or_none(order_id=order_id)
                if not payment:
                    logger.error("[Payment Webhook] Error: No matching payment found.")
                    return self.send_response(data={"detail": "No matching payment found."})
                if payment.status == PaymentStatusChoices.on_process:
                    payment.handle_payment_failed(body)
                    create_order_from_cart(payment.user, payment, order_status=OrderStatusChoices.payment_failed)

            return self.send_response(data={"detail": "success"})
        except Exception as e:
            logger.error(f"[Payment Webhook] Error handling: {str(e)}")
            return self.send_response(data={"detail": "success"})
