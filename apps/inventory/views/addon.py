from apps.common.views import AppModelCUDAPIViewSet, AppModelListAPIViewSet, get_upload_api_view
from apps.inventory.models import AddOn, AddOnImage
from apps.inventory.serializers import AddonCUDSerializer, AddonListSerializer


class AddOnCUDAPIViewSet(AppModelCUDAPIViewSet):
    """
    AddOnCUDAPIViewSet is a viewset for handling Create, Update, and Delete operations
    on the AddOn model.
    """

    queryset = AddOn.objects.all()
    serializer_class = AddonCUDSerializer


class AddOnListAPIViewSet(AppModelListAPIViewSet):
    """
    AddOnListAPIViewSet is a viewset that provides a list API view for the AddOn model.
    """

    queryset = AddOn.objects.active()
    serializer_class = AddonListSerializer


AddonImageUploadAPIView = get_upload_api_view(meta_model=AddOnImage)
