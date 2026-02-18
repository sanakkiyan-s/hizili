from django.db.models import Count, F, IntegerField, OuterRef, Q, Subquery
from django.utils import timezone
from drf_spectacular.utils import extend_schema, extend_schema_view

from apps.common.views import AppAPIView, AppModelListAPIViewSet
from apps.mobile_api.helpers import apply_coupon_to_cart
from apps.mobile_api.serializers import AppCouponListSerializer, ApplyCouponSerializer
from apps.order.models import Coupon


@extend_schema_view(
    list=extend_schema(exclude=False),
    retrieve=extend_schema(exclude=True),
    create=extend_schema(exclude=True),
    update=extend_schema(exclude=True),
    partial_update=extend_schema(exclude=True),
    destroy=extend_schema(exclude=True),
    get_meta_for_table_handler=extend_schema(exclude=True),
)
@extend_schema(tags=["Coupon"])
class AppCouponListAPIViewSet(AppModelListAPIViewSet):
    """
    API viewset to retrieve a list of active and currently valid coupons for the app.

    Coupons returned must:
    - Be marked as active (`is_active=True`)
    - Either have no start date or start date <= current datetime
    - Either have no end date or end date >= current datetime
    """

    queryset = Coupon.objects.filter(is_active=True, is_visible=True)
    serializer_class = AppCouponListSerializer


def get_queryset(self):
    """
    Optimized queryset returning active, visible coupons valid today and not exceeding usage limits.
    """
    today = timezone.localtime(timezone.now()).date()
    user = self.get_user()
    queryset = (
        super()
        .get_queryset()
        .filter(
            Q(valid_from__isnull=True) | Q(valid_from__lte=today), Q(valid_to__isnull=True) | Q(valid_to__gte=today)
        )
    )

    if user:
        # Subquery to count usage per coupon for this user
        user_coupon_usage = (
            user.related_orders.filter(coupon=OuterRef("pk"), coupon__is_limited_usage=True)
            .values("coupon")
            .annotate(usage_count=Count("coupon"))
            .values("usage_count")
        )

        # Use Coalesce to treat NULL as 0
        queryset = queryset.annotate(usage_count=Subquery(user_coupon_usage, output_field=IntegerField())).filter(
            Q(is_limited_usage=False) | Q(is_limited_usage=True, usage_count__lt=F("usage_limit_count"))
        )

    return queryset


class ApplyCouponAPIView(AppAPIView):
    """
    API view to apply a coupon code to the user's cart.

    The view handles:
    - Validating the coupon code
    - Applying the coupon to the user's cart
    """

    serializer_class = ApplyCouponSerializer

    @extend_schema(tags=["Coupon"])
    def post(self, request, *args, **kwargs):
        """
        Handles POST requests to apply a coupon code.

        Validates the coupon and applies it to the user's cart if valid.
        """

        user = self.get_user()
        serializer = self.get_valid_serializer()
        coupon_code = serializer.validated_data.get("coupon_code")
        status, message = apply_coupon_to_cart(user, coupon_code)
        if status:
            return self.send_response(message)
        return self.send_error_response(message)


class RemoveCouponAPIView(AppAPIView):
    """
    API View to remove an applied coupon from the user's cart.

    Method:
        POST

    Returns:
        200 OK - If a coupon was successfully removed.
        400 Bad Request - If no coupon was applied to the user's cart.
    """

    @extend_schema(tags=["Coupon"])
    def post(self, request):
        """
        Remove the applied coupon from the user's cart.
        """

        user = self.get_user()

        if not (cart := user.related_carts) or not cart.coupon:
            return self.send_error_response({"detail": "No coupon applied."})

        cart.coupon = None
        cart.save()

        return self.send_response({"detail": "Coupon removed successfully."})
