from django.db import models

from apps.common.models import (
    COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    COMMON_CHAR_FIELD_MAX_LENGTH,
    BaseActiveModel,
    BaseFileUploadModel,
)
from apps.inventory.config import CategoryLabelTypeChoices


class CategoryImage(BaseFileUploadModel):
    """
    Model to store Category Image.

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid,
        FK          - created_by
        File        - file
        Datetime    - created, modified
        Boolean     - is_active, is_deleted
    """

    pass


class Category(BaseActiveModel):
    """
    This is model to store Category details.

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, deleted_by, image
        Datetime    - created, modified, deleted, paid_on
        Boolean     - is_active
        Character   - identity
    """

    identity = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, unique=True)
    image = models.ForeignKey(
        CategoryImage,
        on_delete=models.SET_NULL,
        **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    )
    position = models.PositiveIntegerField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG, unique=True)
    label = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        choices=CategoryLabelTypeChoices.values,
        default=CategoryLabelTypeChoices.normal,
    )

    def __str__(self):
        return self.identity

    class Meta:
        default_related_name = "related_category"
