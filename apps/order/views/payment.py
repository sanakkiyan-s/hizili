from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema

from apps.common.views import AppAPIView
from apps.order.models import Payment
from apps.order.serializers import MakePaymentSerializer, VerifyPaymentSerializer


class MakePaymentAPIView(AppAPIView):
    """
    API view to initiate a Razorpay payment for a user's cart.

    It checks whether the cart is not empty and creates a payment object. Then, it returns
    the Razorpay order details required for the frontend to initiate the payment process.
    """

    serializer_class = MakePaymentSerializer

    @extend_schema(tags=["Cart"])
    def post(self, request, *args, **kwargs):
        """
        Handle POST request to create Razorpay payment order.

        Returns:
            JSON response with Razorpay order data or validation error.
        """

        user = self.get_user()

        if not user.name or not user.email:
            return self.send_error_response("Please Update your Name and Email address to place order.")

        serializer = self.get_valid_serializer()
        order_data = serializer.save()
        return self.send_response(data=order_data)


class VerifyPaymentAPIView(AppAPIView):
    """
    API view to verify Razorpay payment using the response data received after payment.

    It validates the payment signature and updates the payment status accordingly.
    """

    serializer_class = VerifyPaymentSerializer

    @extend_schema(tags=["Cart"])
    def post(self, request, *args, **kwargs):
        """
        Handle POST request to verify Razorpay payment signature.

        Returns:
            JSON response indicating whether the payment is verified.
        """

        payment = get_object_or_404(Payment, uuid=kwargs.get("uuid"))
        serializer = self.get_valid_serializer()
        try:
            payment.verify_payment_completion(serializer.validated_data)
            return self.send_response(data={"verified": True, "message": "Payment verified successfully."})
        except Exception:
            return self.send_error_response(data={"verified": False, "message": "Invalid payment signature."})
