import base64

from apps.access.config import UserTypeChoices
from apps.administration.config import ExportTypeChoices
from apps.administration.models import KitchenInventoryUpload
from apps.administration.serializers import UploadListSerializer
from apps.administration.tasks import upload_kitchen_inventory
from apps.common.views import AppAPIView, AppModelListAPIViewSet
from apps.kitchen.models import Kitchen


class KitchenInventoryUploadAPIView(AppAPIView):
    """API View for export kitchen inventory list"""

    def post(self, request):
        """To Handle the export reports"""

        user = self.get_user()
        type = request.data.get("type", None)

        if not type:
            return self.send_error_response({"error": "Type is Required"})

        elif type == ExportTypeChoices.kitchen:
            kitchen_id = int(request.data.get("kitchen", None)) if request.data.get("kitchen", None) else None
            file = request.data.get("file", None)
            encoded_file = base64.b64encode(file.read()).decode("utf-8")
            if user.user_type == UserTypeChoices.kitchen:
                kitchen_id = Kitchen.objects.get(kitchen_user=user).id
            else:
                if not kitchen_id or not file:
                    return self.send_error_response({"error": "Kitchen ID and File Both are Required"})

            kitchen_instance = Kitchen.objects.get(id=kitchen_id)
            upload_record = KitchenInventoryUpload.objects.create(
                user=user, type=ExportTypeChoices.kitchen, kitchen=kitchen_instance
            )
            upload_kitchen_inventory.delay(upload_record_id=upload_record.id, file=encoded_file, kitchen_id=kitchen_id)

            return self.send_response({"message": "Upload initiated"})


class KitchenInventoryUploadListViewSet(AppModelListAPIViewSet):
    """Serializer class for List kitchen exports"""

    queryset = KitchenInventoryUpload.objects.all().order_by("-created_at")
    serializer_class = UploadListSerializer
    filterset_fields = ["kitchen"]

    all_table_columns = {"name": "User", "status": "Status", "error_file": "Error File", "created_at": "Uploaded On"}

    def get_meta_for_table(self) -> dict:
        return {"columns": self.get_table_columns()}
