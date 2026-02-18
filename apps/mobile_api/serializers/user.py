from apps.access.models import User
from apps.common.serializers import AppReadOnlyModelSerializer, BaseFileRetrieveSerializer


class AppUserDetailSerializer(AppReadOnlyModelSerializer):
    """Serializer class for App User Details"""

    profile_picture = BaseFileRetrieveSerializer()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = User
        fields = ["id", "name", "email", "phone_number", "date_of_birth", "profile_picture", "coin"]
