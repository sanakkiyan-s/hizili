from apps.administration.views import NoteCUDAPIViewSet, NoteDetailViewSet
from apps.common.router import SimpleRouter

router = SimpleRouter()

app_name = "administration"

API_URL_PREFIX = "api/admin/"

router.register(f"{API_URL_PREFIX}note/cud", NoteCUDAPIViewSet)
router.register(f"{API_URL_PREFIX}note/detail", NoteDetailViewSet)
urlpatterns = [] + router.urls
