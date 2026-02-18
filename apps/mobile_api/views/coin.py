from django.conf import settings
from drf_spectacular.utils import extend_schema, extend_schema_view

from apps.common.views import AppAPIView, AppModelListAPIViewSet
from apps.reward.models import CoinLedger
from apps.reward.serializers import CoinLedgerListSerializer


@extend_schema_view(
    list=extend_schema(exclude=False),
    retrieve=extend_schema(exclude=True),
    create=extend_schema(exclude=True),
    update=extend_schema(exclude=True),
    partial_update=extend_schema(exclude=True),
    destroy=extend_schema(exclude=True),
    get_meta_for_table_handler=extend_schema(exclude=True),
)
@extend_schema(tags=["Coin"])
class CoinDetailListAPIViewSet(AppModelListAPIViewSet):
    """
    CoinDetailListAPIView is a view that handles the retrieval of a user's coin details and ledger entries.
    """

    queryset = CoinLedger.objects.all()
    serializer_class = CoinLedgerListSerializer

    def get_queryset(self):
        return self.queryset.filter(user=self.get_user()).order_by("-created_at")


class ApplyCoinAPIView(AppAPIView):
    """
    API view to apply coins to a user's cart.
    """

    @extend_schema(tags=["Coin"])
    def post(self, request, *args, **kwargs):
        user = self.get_user()
        coin = user.coin

        if coin <= 0:
            return self.send_error_response("You don't have enough coins.")

        cart = user.related_carts
        if not cart:
            return self.send_error_response("No cart found for user.")

        payable_amount = cart.payable_amount

        if payable_amount <= 99:
            return self.send_error_response("Amount must be 99 or more to apply coins.")
        max_usable = min(coin, settings.MAX_REDEEMABLE_COINS)

        # Ensure we don't reduce payable below ₹10
        if payable_amount - max_usable < 10:
            used_coin = payable_amount - 10  # Just reduce to 10
            used_coin = max(0, int(used_coin))
        else:
            used_coin = int(max_usable)

        cart.is_coin_used = True
        cart.used_coins = used_coin
        cart.save()
        user.coin -= used_coin
        user.save()

        return self.send_response("coins Applied successfully.")


class RemoveAppliedCoinAPIView(AppAPIView):
    """Remove applied coins from the user's cart."""

    @extend_schema(tags=["Coin"])
    def post(self, request, *args, **kwargs):
        user = self.get_user()
        cart = user.related_carts

        if not cart or not cart.is_coin_used:
            return self.send_error_response("No applied coins found for the user's cart.")

        user.coin += cart.used_coins
        cart.is_coin_used = False
        cart.used_coins = 0

        cart.save()
        user.save()

        return self.send_response("Applied coins have been removed successfully.")
