from django.db import models
from apps.access.models import User
from apps.common.models import COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG, COMMON_CHAR_FIELD_MAX_LENGTH, BaseModel


class AddressBook(BaseModel):
    """
    Model to store Address Book details.

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, user
        Datetime    - created, modified
        Float       - latitude, longitude
        Char        - address, house_no, building_block,
                    landmark, label, receiver_name
        Bool        - is_current_address
    """

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    map_address = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH)
    name = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH)
    house_no = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH)
    building_block = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG
    )
    landmark = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    label = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH)
    receiver_name = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    latitude = models.FloatField()
    longitude = models.FloatField()
    is_selected = models.BooleanField(default=False)

    class Meta:
        default_related_name = "related_address_books"

    def __str__(self):
        return f"{self.label} - {self.user.name}"


class UserCurrentLocation(BaseModel):
    """
    Model to store Current Location details.

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, user
        Datetime    - created, modified
        Float       - latitude, longitude
    """

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    latitude = models.FloatField()
    longitude = models.FloatField()

    class Meta:
        default_related_name = "related_current_locations"
