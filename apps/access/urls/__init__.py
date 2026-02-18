from .sync import urlpatterns as sync_urlpatterns
from .user import urlpatterns as user_urlpatterns
from .account_delete import urlpatterns as delete_urlpatterns

urlpatterns = sync_urlpatterns + user_urlpatterns + delete_urlpatterns
