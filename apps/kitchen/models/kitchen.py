from django.db import models

from apps.access.models import User
from apps.common.model_fields import AppPhoneNumberField
from apps.common.models import (
    COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    COMMON_CHAR_FIELD_MAX_LENGTH,
    BaseFileUploadModel,
    BaseModel,
)
from apps.kitchen.config import KitchenTypeChoices


class KitchenImage(BaseFileUploadModel):
    """
    Model for Kitchen Profile Picture.

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, deleted_by
        Datetime    - created, modified, deleted
        Boolean     - is_deleted
        FileField   - file
    """

    pass


class Kitchen(BaseModel):
    """
    Model representing a kitchen.

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, image, poc
        Datetime    - created, modified
        Boolean     - is_active
        Char        - identity, gst_number, pan_number, address_line1, address_line2, area
        Choice      - kitchen_type
        Integer     - pincode
        Float       - latitude, longitude
    """

    identity = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH)
    image = models.ForeignKey(KitchenImage, on_delete=models.SET_NULL, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    kitchen_user = models.ForeignKey(User, on_delete=models.SET_NULL, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    poc_name = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH)
    poc_number = AppPhoneNumberField(unique=True)
    uengage_store_id = models.PositiveIntegerField()
    is_open = models.BooleanField(default=True)
    kitchen_type = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        choices=KitchenTypeChoices.values,
        default=KitchenTypeChoices.franchise,
    )

    # Tax & Legal Details
    gst_number = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH)
    pan_number = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH)

    # Address Information
    address_line1 = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH)
    address_line2 = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    area = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH)
    pincode = models.PositiveIntegerField()

    # Location Coordinates
    latitude = models.FloatField()
    longitude = models.FloatField()

    class Meta:
        default_related_name = "related_kitchens"

    def __str__(self):
        return self.identity
