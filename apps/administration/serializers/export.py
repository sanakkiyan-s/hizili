from rest_framework import serializers

from apps.administration.models import ExportRecord
from apps.common.serializers import AppReadOnlyModelSerializer, BaseFileRetrieveSerializer


class ExportListSerializer(AppReadOnlyModelSerializer):
    """Serializer class For Export List Detail"""

    file = BaseFileRetrieveSerializer()
    name = serializers.CharField(source="user.name")

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = ExportRecord
        fields = ["name", "file", "type", "status", "created_at"]
