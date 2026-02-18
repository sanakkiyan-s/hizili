from .category import urlpatterns as url_category
from .home import urlpatterns as url_home
from .product import urlpatterns as url_product
from .user import urlpatterns as url_user
from .order import urlpatterns as url_order
from .ticket import urlpatterns as url_ticket
from .coupon import urlpatterns as url_coupon
from .brewmark import urlpatterns as url_brewmark
from .coin import urlpatterns as url_coin
from .referral import urlpatterns as url_referral
from .combo import urlpatterns as url_combo
from .unauth import urlpatterns as url_unauth
from .force_update import urlpatterns as url_update

urlpatterns = (
    url_category
    + url_home
    + url_product
    + url_user
    + url_order
    + url_ticket
    + url_coupon
    + url_brewmark
    + url_coin
    + url_referral
    + url_combo
    + url_unauth
    + url_update
)
