from drf_spectacular.utils import extend_schema, extend_schema_view

from apps.access.helpers import get_referral_link
from apps.access.models import User
from apps.common.views import AppAPIView
from apps.reward.models import Referral


@extend_schema_view(
    list=extend_schema(exclude=False),
    retrieve=extend_schema(exclude=True),
    create=extend_schema(exclude=True),
    update=extend_schema(exclude=True),
    partial_update=extend_schema(exclude=True),
    destroy=extend_schema(exclude=True),
    get_meta_for_table_handler=extend_schema(exclude=True),
)
@extend_schema(tags=["Referral"])
class ReferralCreateAPIView(AppAPIView):
    """
    API view for creating referrals manually in view logic.
    """

    def post(self, request, *args, **kwargs):
        referral_code = self.get_request().query_params.get("code")
        referred_user = self.get_user()
        referrer_user = User.objects.get_or_none(referral_code=referral_code)

        if not referred_user.is_lead:
            return self.send_error_response("User already has booked an order.")

        if not referrer_user:
            return self.send_error_response("Invalid referral code.")

        if referrer_user.id == referred_user.id:
            return self.send_error_response("You cannot refer yourself.")

        if Referral.objects.filter(referred_user=referred_user).exists():
            return self.send_error_response("This user has already been referred_user.")

        if referrer_user.referral_code != referral_code:
            return self.send_error_response("Invalid referral code for the referrer user.")

        # Create referral directly
        referral = Referral.objects.create(
            referral_code=referral_code, referrer_user=referrer_user, referred_user=referred_user
        )

        return self.send_response(
            {
                "id": referral.id,
                "referral_code": referral.referral_code,
                "referrer_user": referrer_user.id,
                "referred_user": referred_user.id,
            }
        )


class GetReferralLinkAPIView(AppAPIView):
    """
    API view for retrieving the referral link for the current user.
    """

    @extend_schema(tags=["Referral"])
    def get(self, request, *args, **kwargs):
        referral_link = get_referral_link(user=self.get_user())
        return self.send_response({"link": referral_link})
