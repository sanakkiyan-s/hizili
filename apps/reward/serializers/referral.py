from rest_framework import serializers

from apps.access.helpers import get_referral_link
from apps.access.models import User
from apps.common.serializers import AppReadOnlyModelSerializer
from apps.reward.models import Referral


class ReferralCustomerListSerializer(AppReadOnlyModelSerializer):
    """
    ReferralCustomerDetailSerializer is a serializer for representing detailed information
    """

    no_of_orders = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = User
        fields = ["id", "name", "phone_number", "no_of_orders", "is_active", "created_at"]

    def get_no_of_orders(self, user):
        return user.related_orders.count()


class ReferralDashboardSerializer(serializers.Serializer):
    """A List serializer for referral"""

    total_referrals = serializers.SerializerMethodField()
    referral_url = serializers.SerializerMethodField()
    rewarded_coin = serializers.SerializerMethodField()

    def get_total_referrals(self, user):
        """
        Calculate the total number of referrals for a given user.
        """

        return Referral.objects.filter(referrer_user=user).count()

    def get_referral_url(self, user):
        """
        Generate and return the referral code for the given user.
        """

        return get_referral_link(user)

    def get_rewarded_coin(self, user):
        """
        Calculate the total rewarded coins for a given user.
        """

        return sum(referral.rewarded_coin for referral in Referral.objects.filter(referrer_user=user))
