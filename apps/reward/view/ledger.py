from apps.common.views import AppModelListAPIViewSet
from apps.reward.models import CoinLedger
from apps.reward.serializers import CoinLedgerListSerializer


class CoinLedgerListAPIViewSet(AppModelListAPIViewSet):
    """
    CoinLedgerListAPIViewSet is a viewset for listing and filtering CoinLedger objects.
    """

    queryset = CoinLedger.objects.all()
    serializer_class = CoinLedgerListSerializer
    filterset_fields = ["user"]

    all_table_columns = {
        "order": "Order",
        "created_at": "Date & Time",
        "transaction": "Transaction",
        "type": "Credit/Debit",
        "coin": "Coin",
    }

    def get_meta_for_table(self):
        return {"columns": self.get_table_columns()}
