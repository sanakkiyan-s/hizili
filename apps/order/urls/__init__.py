from .payment import urlpatterns as payment_urls
from .webhook import urlpatterns as webhook_urls
from .invoice import urlpatterns as invoice_urls
from .coupon import urlpatterns as coupon_urlpatterns
from .order import urlpatterns as order_url
from .ratings import urlpatterns as ratings_url

urlpatterns = payment_urls + webhook_urls + invoice_urls + coupon_urlpatterns + order_url + ratings_url
