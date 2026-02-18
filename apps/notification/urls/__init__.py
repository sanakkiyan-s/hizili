from .fcm_token import urlpatterns as fcm_urls
from .send_notification import urlpatterns as send_notification_urls

urlpatterns = fcm_urls + send_notification_urls
