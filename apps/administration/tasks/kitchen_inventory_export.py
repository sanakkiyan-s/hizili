from celery import shared_task

from apps.administration.config import ExportStatusChoices
from apps.administration.models import ExportRecord
from apps.common.export import export_common_csv, save_export_on_s3
from apps.kitchen.models import KitchenInventory


@shared_task
def export_kitchen_inventory(export_record_id, kitchen_id):
    """Function for export kitchen inventor"""

    export_record = ExportRecord.objects.get(id=export_record_id)
    file_content = None

    try:
        queryset = KitchenInventory.objects.filter(kitchen=kitchen_id)

        data = []

        for inventory in queryset:
            data.append(
                [
                    inventory.id,
                    inventory.product.identity,
                    inventory.available_quantity,
                    inventory.is_available,
                ]
            )

            file_content = export_common_csv(
                columns=["id", "product", "available_quantity", "is_available"],
                data_for_export=data,
            )

        save_export_on_s3(file_content=file_content, export_record=export_record)

    except Exception:
        export_record.status = ExportStatusChoices.failed

    export_record.save()
