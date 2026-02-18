from apps.administration.serializers import BannerDetailSerializer, BannerListSerializer, BannerUpdateSerializer
from apps.common.views import (
    AppModelListAPIViewSet,
    AppModelRetrieveAPIViewSet,
    AppModelUpdateAPIViewSet,
    get_upload_api_view,
)
from apps.mobile_api.config import BannerTypeChoices
from apps.mobile_api.models import AppHomePageBanner, BannerImage


class BannerUpdateAPIViewSet(AppModelUpdateAPIViewSet):
    """
    BannerUpdateAPIViewSet is a viewset for updating AppHomePageBanner instances.
    """

    queryset = AppHomePageBanner.objects.all()
    serializer_class = BannerUpdateSerializer


class BannerListAPIViewSet(AppModelListAPIViewSet):
    """
    BannerListAPIViewSet is a viewset for listing and retrieving banner objects.
    """

    queryset = AppHomePageBanner.objects.filter(
        type__in=[
            BannerTypeChoices.top_banner,
            BannerTypeChoices.kitchen_offline_banner,
            BannerTypeChoices.today_special_list,
        ]
    )
    serializer_class = BannerListSerializer

    all_table_columns = {
        "identity": "Identity",
        "image": "File",
        "type": "Type",
        "url": "Url",
    }

    def get_meta_for_table(self) -> dict:
        return {"columns": self.get_table_columns()}


class BannerDetailAPIViewSet(AppModelRetrieveAPIViewSet):
    """
    BannerDetailAPIViewSet is a viewset for retrieving detailed information about banners.
    """

    queryset = AppHomePageBanner.objects.all()
    serializer_class = BannerDetailSerializer


BannerImageUploadAPIView = get_upload_api_view(meta_model=BannerImage)
