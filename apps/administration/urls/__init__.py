from .export import urlpatterns as export_urlpatterns
from .upload import urlpatterns as upload_urlpatterns
from .ticket import urlpatterns as ticket_urlpatterns
from .systemlog import urlpatterns as systemlog_urlpatterns
from .dashboard import urlpatterns as dashboard_urlpatterns
from .note import urlpatterns as note_urlpatterns
from .report import urlpatterns as report_urlpatterns
from .user_role import urlpatterns as user_role_urlpatterns
from .banners import urlpatterns as banner_urlpatterns

urlpatterns = (
    export_urlpatterns
    + upload_urlpatterns
    + ticket_urlpatterns
    + dashboard_urlpatterns
    + systemlog_urlpatterns
    + note_urlpatterns
    + report_urlpatterns
    + user_role_urlpatterns
    + banner_urlpatterns
)
