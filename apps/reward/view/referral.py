from django.conf import settings
from django.shortcuts import redirect
from rest_framework.permissions import AllowAny

from apps.access.models import User
from apps.common.views import AppAPIView, AppModelListAPIViewSet, AppModelRetrieveAPIViewSet
from apps.reward.models import Referral
from apps.reward.serializers import ReferralCustomerListSerializer, ReferralDashboardSerializer


class ReferralCustomerListAPIViewSet(AppModelListAPIViewSet):
    """
    API view set for listing referral customers.
    """

    queryset = User.objects.all()
    serializer_class = ReferralCustomerListSerializer

    def get_queryset(self):
        user_id = self.request.query_params.get("id")
        if not user_id:
            return User.objects.none()
        user = User.objects.get_or_none(id=user_id)
        if user:
            return User.objects.filter(
                id__in=Referral.objects.filter(referrer_user=user).values_list("referred_user_id", flat=True)
            )
        return User.objects.none()

    all_table_columns = {
        "id": "Customer ID",
        "name": "Customer Name",
        "phone_number": "Mobile Number",
        "no_of_orders": "No.of Order",
        "is_active": "Status",
        "created_at": "Joined Date",
    }

    def get_meta_for_table(self):
        return {"columns": self.get_table_columns()}


class ReferralDashBoardAPIViewSet(AppModelRetrieveAPIViewSet):
    """
    ReferralDashBoardAPIViewSet is a viewset that provides retrieval functionality for user referral dashboard data.
    """

    queryset = User.objects.all()
    serializer_class = ReferralDashboardSerializer


class ReferralRedirectAppAPIView(AppAPIView):
    permission_classes = [AllowAny]

    def get(self, request, code):
        user = User.objects.filter(referral_code=code).first()
        if not user:
            return self.send_error_response("Invalid referral code")

        play_store_url = (
            "https://play.google.com/store/apps/details" f"?id={settings.PLAYSTORE_APP_ID}&referrer=ref_code%3D{code}"
        )

        return redirect(play_store_url)
