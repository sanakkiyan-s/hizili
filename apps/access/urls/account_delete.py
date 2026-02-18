from django.urls import path

from apps.access.views import DeleteAccount

app_name = "access"

API_USER_URL_PREFIX = "api/user/"

urlpatterns = [path(f"{API_USER_URL_PREFIX}delete/", DeleteAccount.as_view())]
