from django.db import models

from apps.access.models import User
from apps.administration.config import ExportTypeChoices, UpdateStatusChoice
from apps.common.models import (
    COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    COMMON_CHAR_FIELD_MAX_LENGTH,
    BaseFileUploadModel,
    BaseModel,
)
from apps.kitchen.models import Kitchen


class UploadFile(BaseFileUploadModel):
    """data format file for all models"""

    pass


class UploadRecord(BaseModel):
    """
    Holds data about file exports

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, deleted_by, user
        Choice      - status, type
    """

    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name="upload_records",
        **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    )
    type = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        choices=ExportTypeChoices.choices,
    )
    status = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        choices=UpdateStatusChoice.choices,
        default=UpdateStatusChoice.processing,
    )
    error_file = models.ForeignKey(
        UploadFile,
        on_delete=models.CASCADE,
        related_name="upload_error_files",
        **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    )


class KitchenInventoryUpload(UploadRecord):
    """
    Holds data about file exports

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, deleted_by, user,kitchen
        Choice      - status, type
    """

    kitchen = models.ForeignKey(Kitchen, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.kitchen.identity} {self.created_at}"
