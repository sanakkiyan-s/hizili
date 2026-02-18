from apps.access.config import UserTypeChoices
from apps.administration.config import ExportTypeChoices
from apps.administration.models import ExportRecord
from apps.administration.serializers import ExportListSerializer
from apps.administration.tasks import export_kitchen_inventory
from apps.common.views import AllowAdminOnly, AppAPIView, AppModelListAPIViewSet
from apps.kitchen.models import Kitchen


class KitchenInventoryExportAPIView(AppAPIView):
    """API View for export kitchen inventory list"""

    permission_classes = [AllowAdminOnly]
    feature = "Kitchens"

    def post(self, request):
        """To Handle the export reports"""

        user = self.get_user()
        type = request.data.get("type", None)

        if not type:
            return self.send_error_response({"error": "Type is Required"})

        elif type == ExportTypeChoices.kitchen:
            kitchen_id = request.data.get("kitchen", None)
            if user.user_type == UserTypeChoices.kitchen:
                kitchen_id = Kitchen.objects.get(kitchen_user=user).id
            else:
                if not kitchen_id:
                    return self.send_error_response({"error": "Kitchen ID is Required"})

            export_record = ExportRecord.objects.create(user=user, type=ExportTypeChoices.kitchen)
            export_kitchen_inventory.delay(export_record_id=export_record.id, kitchen_id=kitchen_id)
            return self.send_response({"message": "Export initiated"})


class KitchenInventoryExportListViewSet(AppModelListAPIViewSet):
    """Serializer class for List kitchen exports"""

    queryset = ExportRecord.objects.all().order_by("-created_at")
    serializer_class = ExportListSerializer
    filterset_fields = ["user"]
    permission_classes = [AllowAdminOnly]
    feature = "Kitchens"

    all_table_columns = {"name": "User", "status": "Status", "File": "File", "created_at": "Exported On"}

    def get_meta_for_table(self) -> dict:
        return {"columns": self.get_table_columns()}
