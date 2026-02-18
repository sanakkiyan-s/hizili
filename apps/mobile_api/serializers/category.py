from rest_framework import serializers

from apps.common.helpers import get_file_field_url
from apps.common.serializers import AppReadOnlyModelSerializer
from apps.inventory.models import Category


class AppCategoryListSerializer(AppReadOnlyModelSerializer):
    """Serializer class for listing categories"""

    image = serializers.SerializerMethodField()
    url = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = Category
        fields = ["id", "identity", "image", "url", "label"]

    def get_image(self, obj):
        """
        Returns the absolute URL of the image field.
        """

        return get_file_field_url(obj, "image")

    def get_url(self, obj):
        """
        Returns the deep link url.
        """

        url = None
        return url
