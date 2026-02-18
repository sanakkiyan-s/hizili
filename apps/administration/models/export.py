from django.db import models

from apps.access.models import User
from apps.administration.config import ExportStatusChoices, ExportTypeChoices
from apps.common.models import (
    COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    COMMON_CHAR_FIELD_MAX_LENGTH,
    BaseFileUploadModel,
    BaseModel,
)


class Report(BaseFileUploadModel):
    """data format file for all models"""

    pass


class ExportRecord(BaseModel):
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
        related_name="export_records",
        **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    )
    file = models.ForeignKey(Report, on_delete=models.CASCADE, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    type = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        choices=ExportTypeChoices.choices,
    )
    status = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        choices=ExportStatusChoices.choices,
        default=ExportStatusChoices.processing,
    )
