from django.db import models

from apps.common.models import (
    COMMON_CHAR_FIELD_MAX_LENGTH,
    COMMON_NULLABLE_FIELD_CONFIG,
    BaseActiveModel,
    BaseFileUploadModel,
)


class AddOnImage(BaseFileUploadModel):
    """
    Model to store Add On Image.

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid,
        FK          - created_by
        File        - file
        Datetime    - created, modified
        Boolean     - is_active, is_deleted
    """

    pass


class AddOn(BaseActiveModel):
    """
    This is model to store Category details.

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, deleted_by, image
        Datetime    - created, modified, deleted, paid_on
        Boolean     - is_active
        Character   - identity
        Float       - price
    """

    image = models.ForeignKey(AddOnImage, on_delete=models.CASCADE, **COMMON_NULLABLE_FIELD_CONFIG)
    identity = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH)
    price = models.FloatField(default=0)
