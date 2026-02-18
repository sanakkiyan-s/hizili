from django.db.models import Prefetch

from apps.customer.models import BrewMark, CartItem
from apps.inventory.models import Combo, ComboItem


def get_combos_queryset_mobile_api(self):
    """
    Retrieves the latest 6 active combos with related data.

    Returns:
        List of Combo instances with preloaded relations.
    """

    user = self.get_user()

    # Fetch combos with related ComboItems and their products/variants
    combo_items_prefetch = Prefetch(
        "related_comboitems",
        queryset=ComboItem.objects.select_related("product", "variant"),
        to_attr="prefetched_comboitems",
    )
    cart_items_prefetch = Prefetch(
        "related_cart_items",
        queryset=CartItem.objects.filter(cart__user=user).select_related("variant"),
        to_attr="user_cart_items",
    )

    brewmarks_prefetch = Prefetch(
        "related_brewmarks",
        queryset=BrewMark.objects.filter(user=user),
        to_attr="user_brewmarks",
    )

    # Step 3: Final queryset
    queryset = (
        Combo.objects.active()
        .prefetch_related(combo_items_prefetch, cart_items_prefetch, brewmarks_prefetch)
        .select_related("image")
        .order_by("-created_at")
    )

    return queryset
