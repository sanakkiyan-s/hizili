from .address import urlpatterns as address_url
from .customer import urlpatterns as customer_url
from .lead import urlpatterns as lead_url
from .cart import urlpatterns as cart_url
from .brewmark import urlpatterns as brewmark_url
from .location_request import urlpatterns as location_request_url

urlpatterns = address_url + customer_url + lead_url + cart_url + brewmark_url + location_request_url
