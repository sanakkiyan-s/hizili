from apps.access.config import UserTypeChoices
from apps.common.views import AllowKitchenOnly, AppModelUpdateAPIViewSet
from apps.kitchen.serializers import KitchenOrderStatusUpdateSerializer
from apps.order.models import Order


class KitchenOrderStatusUpdateAPIViewSet(AppModelUpdateAPIViewSet):
    """
    API ViewSet for updating the kitchen status of an order by kitchen users.

    This view:
    - Uses the `KitchenOrderStatusUpdateSerializer` to validate and update the kitchen status.
    - Allows only users with `kitchen` role to access and update their related orders.
    - Filters the queryset to return only the orders associated with the logged-in kitchen user.

    Permissions:
    - Restricted to authenticated users with `kitchen` role using `AllowKitchenOnly`.

    Expected behavior:
    - Only orders linked to the requesting kitchen user can be updated.
    - The update is allowed only when business rules defined in the serializer are satisfied.
    """

    queryset = Order.objects.all()
    serializer_class = KitchenOrderStatusUpdateSerializer
    permission_classes = [AllowKitchenOnly]

    def get_queryset(self):
        """
        Filter queryset to include only orders belonging to the authenticated kitchen user.
        """
        queryset = super().get_queryset()
        user = self.get_user()
        if user.user_type == UserTypeChoices.kitchen:
            return queryset.filter(kitchen__kitchen_user=user)
        return queryset.none()
