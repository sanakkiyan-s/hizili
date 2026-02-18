from django.urls import path

from apps.administration.views import ReportAPIView

app_name = "administration"

API_URL_PREFIX = "api/admin/"

urlpatterns = [path(f"{API_URL_PREFIX}reports/", ReportAPIView.as_view())]
