from django.urls import path

from apps.mobile_api.views import GetReferralLinkAPIView, ReferralCreateAPIView

app_name = "mobile_api"

API_URL_PREFIX = "api/"

urlpatterns = [
    path(f"{API_URL_PREFIX}invite/", ReferralCreateAPIView.as_view()),
    path(f"{API_URL_PREFIX}referral/link/", GetReferralLinkAPIView.as_view()),
]
