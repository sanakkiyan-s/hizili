from rest_framework import serializers


class GenericActiveFieldSerializer(serializers.Serializer):
    """Serializer class for change is_active field"""

    is_active = serializers.BooleanField()
