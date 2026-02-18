from apps.access.models import User
from apps.common.serializers import AppReadOnlyModelSerializer, BaseFileRetrieveSerializer, BaseIdentitySerializer


class BaseUserSerializer(AppReadOnlyModelSerializer):
    """Base Serializer for User list"""

    profile_picture = BaseFileRetrieveSerializer()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = User
        fields = ["id", "name", "phone_number", "user_type", "is_active", "profile_picture"]


class BaseUserDetailSerializer(BaseUserSerializer):
    """Base Serializer for User list"""

    profile_picture = BaseFileRetrieveSerializer()
    user_role = BaseIdentitySerializer()

    class Meta(BaseUserSerializer.Meta):
        model = BaseUserSerializer.Meta.model
        fields = BaseUserSerializer.Meta.fields + ["email", "date_of_birth", "profile_picture", "user_role"]
