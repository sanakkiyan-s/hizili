from django.db import models

from apps.common.models import (
    COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    COMMON_CHAR_FIELD_MAX_LENGTH,
    BaseActiveModel,
    BaseFileUploadModel,
)
from apps.mobile_api.config import BannerTypeChoices


class BannerImage(BaseFileUploadModel):
    """
    Model to store App Banner Image details.

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid,
        FK          - created_by
        File        - file
        Datetime    - created, modified
        Boolean     - is_active, is_deleted
    """

    pass


class AppHomePageBanner(BaseActiveModel):
    """
    Model to store App Banner Image details.

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, image
        Datetime    - created, modified
        Bool        - is_active
        Char        - identity
        Int         - order
        Choice      - type
    """

    identity = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH)
    image = models.ForeignKey(BannerImage, on_delete=models.CASCADE)
    order = models.PositiveIntegerField(default=0)
    type = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, choices=BannerTypeChoices.values)
    url = models.CharField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)

    def __str__(self):
        return f"{self.identity} - {self.type}"
