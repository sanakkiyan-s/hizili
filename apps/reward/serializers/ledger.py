from apps.common.serializers import AppReadOnlyModelSerializer
from apps.reward.models import CoinLedger


class CoinLedgerListSerializer(AppReadOnlyModelSerializer):
    """
    Serializer for listing CoinLedger objects.
    """

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = CoinLedger
        fields = ["id", "type", "transaction", "order", "coin", "created_at"]
