from django.urls import path

from apps.mobile_api.views import HomePageAPIView

app_name = "mobile_api"

API_URL_PREFIX = "api/"

urlpatterns = [
    path(f"{API_URL_PREFIX}home-page/", HomePageAPIView.as_view()),
    path(f"{API_URL_PREFIX}home-page/<int:section_id>/", HomePageAPIView.as_view()),
]
