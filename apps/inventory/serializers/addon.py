from rest_framework import serializers

from apps.common.serializers import AppReadOnlyModelSerializer, AppWriteOnlyModelSerializer, BaseFileRetrieveSerializer
from apps.inventory.models import AddOn, AddOnImage


class AddonCUDSerializer(AppWriteOnlyModelSerializer):
    """
    AddonCUDSerializer is a serializer for handling Create, Update, and Delete operations
    on the AddOn model. It extends the AppWriteOnlyModelSerializer to ensure that only
    write operations are allowed.
    """

    image = serializers.PrimaryKeyRelatedField(queryset=AddOnImage.objects.all(), required=False, allow_null=True)

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = AddOn
        fields = ["image", "identity", "price"]


class AddonListSerializer(AppReadOnlyModelSerializer):
    """Serializer for addons list"""

    image = BaseFileRetrieveSerializer()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = AddOn
        fields = ["id", "image", "identity", "price", "is_active"]
