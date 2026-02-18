from .category import urlpatterns as url_category
from .product import urlpatterns as url_product
from .special_menu import urlpatterns as url_special_menu
from .combo import urlpatterns as url_combo
from .addon import urlpatterns as url_addons

urlpatterns = url_category + url_product + url_special_menu + url_combo + url_addons
