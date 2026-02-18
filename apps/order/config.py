from djchoices import ChoiceItem, DjangoChoices


class PaymentStatusChoices(DjangoChoices):
    """Choices for payment status."""

    on_process = ChoiceItem("on_process", "On Process")
    success = ChoiceItem("success", "Success")
    failed = ChoiceItem("failed", "Failed")


class CouponUserTypeChoices(DjangoChoices):
    """Choices to handle Coupon User Type."""

    all_user = ChoiceItem("all_user", "All User")
    existing_user = ChoiceItem("existing_user", "Existing User")
    new_user = ChoiceItem("new_user", "New User")


class CouponAppliedOnChoices(DjangoChoices):
    """Choices to handle Coupon applied on."""

    categories = ChoiceItem("categories", "Categories")
    order_item = ChoiceItem("order_item", "Order Item")


class OrderStatusChoices(DjangoChoices):
    """Choices for order status."""

    order_placed = ChoiceItem("order_placed", "Order Placed")
    preparing = ChoiceItem("preparing", "Preparing")
    on_the_way = ChoiceItem("on_the_way", "On the way")
    arrived_doorstep = ChoiceItem("arrived_doorstep", "Arrived Doorstep")
    delivered = ChoiceItem("delivered", "Delivered")
    payment_failed = ChoiceItem("payment_failed", "Payment Failed")
    cancelled = ChoiceItem("cancelled", "Cancelled")


class DeliveryPartnerStatusChoices(DjangoChoices):
    """Choices for delivery partner status."""

    assign_pending = ChoiceItem("assign_pending", "Assign Pending")
    on_the_way_to_kitchen = ChoiceItem("on_the_way_to_kitchen", "On the way to Kitchen")
    arrived_kitchen = ChoiceItem("arrived_kitchen", "Arrived Kitchen")
    on_the_way_to_customer = ChoiceItem("on_the_way_to_customer", "On the way To Customer")
    arrived_customer_doorstep = ChoiceItem("arrived_customer_doorstep", "Arrived Customer Doorstep")
    delivered = ChoiceItem("delivered", "Delivered")


class KitchenStatusChoices(DjangoChoices):
    """Choices for kitchen status."""

    waiting_for_acceptance = ChoiceItem("waiting_for_acceptance", "Waiting for Acceptance")
    preparing = ChoiceItem("preparing", "Preparing")
    ready = ChoiceItem("ready", "Ready")
    picked = ChoiceItem("picked", "Picked")
    cancelled = ChoiceItem("cancelled", "Cancelled")
