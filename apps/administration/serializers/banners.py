from rest_framework import serializers

from apps.common.helpers import get_file_field_url
from apps.common.serializers import AppReadOnlyModelSerializer, AppWriteOnlyModelSerializer, BaseFileRetrieveSerializer
from apps.mobile_api.models import AppHomePageBanner, BannerImage


class BannerListSerializer(AppReadOnlyModelSerializer):
    """
    Serializer for listing banners on the homepage.
    """

    image = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = AppHomePageBanner
        fields = ["id", "identity", "image", "type", "url"]

    def get_image(self, obj):
        """
        Returns the absolute URL of the image field.
        """

        return get_file_field_url(obj, "image")


class BannerUpdateSerializer(AppWriteOnlyModelSerializer):
    """
    BannerUpdateSerializer is a serializer for updating banner information on the homepage.
    """

    image = serializers.PrimaryKeyRelatedField(queryset=BannerImage.objects.all(), required=False, allow_null=True)
    url = serializers.CharField(required=False, allow_null=True, allow_blank=True)

    class Meta(AppWriteOnlyModelSerializer.Meta):
        model = AppHomePageBanner
        fields = ["image", "url"]


class BannerDetailSerializer(AppReadOnlyModelSerializer):
    """
    BannerDetailSerializer is a serializer for the AppHomePageBanner model
    """

    image = BaseFileRetrieveSerializer()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = AppHomePageBanner
        fields = ["identity", "image", "type", "url"]
