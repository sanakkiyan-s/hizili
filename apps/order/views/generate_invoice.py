import pdfkit
from django.http import HttpResponse
from django.template.loader import render_to_string

from apps.access.config import UserTypeChoices
from apps.common.views import AppAPIView
from apps.customer.config import CartItemTypeChoice
from apps.inventory.config import DiscountTypeChoices
from apps.order.models import Invoice, Order


class InvoicePDFAPIView(AppAPIView):
    """
    API view to generate and return an invoice PDF for a specific order.
    """

    def get(self, request, *args, **kwargs):
        user = self.get_user()
        order_id = kwargs.get("order")
        order = Order.objects.get_or_none(id=order_id)
        invoice = Invoice.objects.get_or_none(order=order) if order else None

        if not invoice:
            return self.send_error_response("No Invoice Found !")

        if user.user_type != UserTypeChoices.admin and (
            invoice.user != user and (not order.kitchen or order.kitchen.kitchen_user != user)
        ):
            return self.send_error_response("This invoice is not generated for you")

        related_items = order.related_order_items.all()

        context = {
            "customer_name": f"{order.user.name}",
            "invoice_no": f"#Invoice{invoice.id}",
            "date": f"{invoice.created_at.date()}",
            "order_no": f"{order.id}",
            "place_of_supply": f"{order.kitchen.area}",
            "items": [
                {
                    "name": str(item.variant) if item.type == CartItemTypeChoice.product else item.combo.identity,
                    "qty": item.quantity,
                    "rate": item.variant.price
                    if item.type == CartItemTypeChoice.product
                    else item.combo.discounted_price,
                    "discount": (
                        f"₹ {item.variant.discount.get('discount', 0)}"
                        if item.type == CartItemTypeChoice.product
                        and item.variant
                        and item.variant.discount
                        and item.variant.discount.get("discount_type") == DiscountTypeChoices.flat
                        else f"{item.variant.discount.get('discount', 0)} %"
                        if item.type == CartItemTypeChoice.product and item.variant and item.variant.discount
                        else f"₹ {item.combo_detail.get('discount', 0)}"
                        if item.combo_detail and item.combo_detail.get("discount_type") == DiscountTypeChoices.flat
                        else f"{item.combo_detail.get('discount', 0)} %"
                    ),
                    "taxable_amount": item.total_price,
                    "cgst": 9.0,
                    "sgst": 9.0,
                    "cgst_amt": round(item.total_price * 0.09, 2),
                    "sgst_amt": round(item.total_price * 0.09, 2),
                    "total": round(item.total_price + item.gst_amount(), 2),
                }
                for item in related_items
            ],
            "map_address": order.map_address,
            "item_total": round(order.total_item_price + (order.total_item_price * 0.18), 2),
            "coupon_discount": order.coupon_discount_amount,
            "delivery_fee": round(order.delivery_fee + (order.delivery_fee * 0.18), 2)
            if not order.is_free_delivery
            else 0,
            "round_off": order.round_off,
            "used_coin": f"- {order.used_coins}" if order.used_coins > 0 else 0,
            "invoice_value": order.payable_amount,
        }

        html_string = render_to_string("invoice_template.html", context)
        pdf = pdfkit.from_string(html_string, False)

        response = HttpResponse(pdf, content_type="application/pdf")
        response["Content-Disposition"] = 'inline; filename="invoice.pdf"'
        return response
