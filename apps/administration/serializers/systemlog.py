from rest_framework import serializers

from apps.administration.models import SystemLog
from apps.common.serializers import AppReadOnlyModelSerializer


class SystemLogListSerializer(AppReadOnlyModelSerializer):
    """List serializer for System log"""

    model = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = SystemLog
        fields = ["type", "user", "model", "action", "message", "created_at"]

    def get_model(self, obj):
        if obj.content_type:
            return obj.content_type.model_class().__name__
        return None
