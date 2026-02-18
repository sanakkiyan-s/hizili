# flake8: noqa
from .kitchen import urlpatterns as kitchen_urls
from .inventory import urlpatterns as inventory_urls
from .order import urlpatterns as order_urls

urlpatterns = kitchen_urls + inventory_urls + order_urls
