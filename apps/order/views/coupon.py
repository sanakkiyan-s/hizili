from django_filters import rest_framework as filter

from apps.common.views import (
    AllowAdminOnly,
    AppModelCUDAPIViewSet,
    AppModelListAPIViewSet,
    AppModelRetrieveAPIViewSet,
    get_upload_api_view,
)
from apps.order.config import CouponAppliedOnChoices, CouponUserTypeChoices
from apps.order.models import Coupon, CouponThumbnail
from apps.order.serializers import CouponCUDSerializer, CouponDetailSerializer, CouponListSerializer


class CouponCUDAPIViewSet(AppModelCUDAPIViewSet):
    """
    ViewSet for Creating and Updating Coupon instances.
    """

    queryset = Coupon.objects.all()
    serializer_class = CouponCUDSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Coupons"


class CouponFilter(filter.FilterSet):
    """
    CouponFilter is a filter set for filtering Coupon objects based on specific fields.
    Filters:
        - valid_to: Filters coupons by the 'valid_to' field using a date lookup expression.
        - is_active: Filters coupons by their 'is_active' status.
    Meta:
        - model: Specifies the Coupon model to be filtered.
        - fields: Defines the fields available for filtering ('is_active' and 'valid_to').
    """

    valid_to = filter.DateFilter(field_name="valid_to", lookup_expr="date")

    class Meta:
        model = Coupon
        fields = ["is_active", "valid_to", "coupon_applied_on", "user_type"]


class CouponListAPIViewSet(AppModelListAPIViewSet):
    """
    ViewSet for listing Coupon instances.

    This ViewSet provides read-only access for retrieving a list of all coupons.
    It is typically used in GET requests to display available coupons to users.
    """

    queryset = Coupon.objects.all()
    serializer_class = CouponListSerializer
    search_fields = ["coupon_code"]
    filterset_class = CouponFilter
    permission_classes = [AllowAdminOnly]
    feature = "Coupons"

    all_table_columns = {
        "coupon_code": "Coupon",
        "discount_value": "Coupon Value",
        "coupon_applied_on": "Coupon Type",
        "user_type": "User type",
        "valid_to": "Valid Upto",
        "is_active": "Status",
        "created_at": "Created Date",
    }

    def get_meta_for_table(self) -> dict:
        data = {
            "columns": self.get_table_columns(),
            "filter_data": {
                "coupon_applied_on": self.serialize_choices(CouponAppliedOnChoices.values),
                "user_type": self.serialize_choices(CouponUserTypeChoices.values),
            },
        }
        return data


class CouponDetailAPIViewSet(AppModelRetrieveAPIViewSet):
    """
    ViewSet for detail Coupon instances.

    This ViewSet provides read-only access for retrieving a list of all coupons.
    It is typically used in GET requests to display available coupons to users.
    """

    queryset = Coupon.objects.all()
    serializer_class = CouponDetailSerializer
    permission_classes = [AllowAdminOnly]
    feature = "Coupons"


CouponThumbnailImageUploadAPIView = get_upload_api_view(meta_model=CouponThumbnail)
