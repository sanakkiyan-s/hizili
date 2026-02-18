import base64
from io import StringIO

import pandas as pd
from celery import shared_task

from apps.administration.config import UpdateStatusChoice
from apps.administration.models import KitchenInventoryUpload
from apps.common.uploads import save_uploads_on_s3
from apps.kitchen.models import KitchenInventory


@shared_task
def upload_kitchen_inventory(upload_record_id, file, kitchen_id):
    """Function for uploading kitchen inventory file"""

    uploaded_record = KitchenInventoryUpload.objects.get(id=upload_record_id)
    errors = {}
    failed_rows = []
    file_data = StringIO(base64.b64decode(file).decode("utf-8"))
    try:
        df = pd.read_csv(file_data)

        for index, row in df.iterrows():
            inventory_id = row["id"]
            available_quantity = row["available_quantity"]
            is_available = str(row["is_available"]).lower() == "true"

            try:
                inventory = KitchenInventory.objects.get(id=inventory_id)
                if inventory.kitchen_id != kitchen_id:
                    raise ValueError("Given Inventory ID does not belong to the specified kitchen")
                inventory.available_quantity = available_quantity
                inventory.is_available = is_available
                inventory.save()
                # Remove the row if updated successfully
                df.drop(index, inplace=True)

            except KitchenInventory.DoesNotExist:
                errors[index] = "No inventory found for the given ID"
                row_dict = row.to_dict()
                row_dict["error"] = "No inventory found for the given ID"
                failed_rows.append(row_dict)

            except ValueError as e:
                errors[index] = str(e)
                row_dict = row.to_dict()
                row_dict["error"] = str(e)
                failed_rows.append(row_dict)

            except Exception as e:
                errors[index] = str(e)
                row_dict = row.to_dict()
                row_dict["error"] = str(e)
                failed_rows.append(row_dict)

        if failed_rows:
            failed_df = pd.DataFrame(failed_rows)
            csv_buffer = StringIO()
            failed_df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)
            uploaded_record.status = UpdateStatusChoice.partially_success
            save_uploads_on_s3(file_content=csv_buffer, upload_record=uploaded_record)
        else:
            uploaded_record.status = UpdateStatusChoice.success

    except Exception:
        uploaded_record.status = UpdateStatusChoice.failed

    uploaded_record.save()
