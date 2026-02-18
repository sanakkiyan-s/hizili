from rest_framework import serializers

from apps.administration.models import KitchenInventoryUpload
from apps.common.serializers import AppReadOnlyModelSerializer, BaseFileRetrieveSerializer


class UploadListSerializer(AppReadOnlyModelSerializer):
    """Serializer class For Export List Detail"""

    error_file = BaseFileRetrieveSerializer()
    name = serializers.CharField(source="user.name")

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = KitchenInventoryUpload
        fields = ["name", "error_file", "type", "status", "created_at"]
