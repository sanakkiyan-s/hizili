from rest_framework import serializers

from apps.common.helpers import get_file_field_url
from apps.common.serializers import AppReadOnlyModelSerializer
from apps.mobile_api.config import CardTypeChoices, SectionTypeChoices
from apps.mobile_api.models import AppHomePageBanner


class AppBannerSerializer(AppReadOnlyModelSerializer):
    """Serializer for AppBanner."""

    image = serializers.SerializerMethodField()

    class Meta:
        model = AppHomePageBanner
        fields = ["image", "url"]

    def get_image(self, obj):
        """
        Returns the absolute URL of the image field.
        """

        return get_file_field_url(obj, "image")


class SectionSerializer(serializers.Serializer):
    """Serializer for dynamic sections on the home page."""

    name = serializers.CharField()
    type = serializers.ChoiceField(choices=SectionTypeChoices.choices)
    card_type = serializers.ChoiceField(choices=CardTypeChoices.choices, required=False)
    position = serializers.IntegerField()
    items = serializers.ListField(child=serializers.DictField())


class HomePageSerializer(serializers.Serializer):
    """Serializer to structure the entire home page response."""

    top_banner = AppBannerSerializer(required=False)
    sections = SectionSerializer(many=True)
