from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone

from apps.access.config import LeadTypeChoice, UserTypeChoices
from apps.common.managers import UserManager
from apps.common.model_fields import AppPhoneNumberField
from apps.common.models import (
    COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    COMMON_CHAR_FIELD_MAX_LENGTH,
    BaseActiveModel,
    BaseFileUploadModel,
)


class UserProfilePicture(BaseFileUploadModel):
    """
    Model for store User's profile picture

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, deleted_by
        Datetime    - created, modified, deleted
        Boolean     - is_deleted
        FileField   - file
    """

    pass


class User(BaseActiveModel, AbstractUser):
    """
    User model for the entire application.
    This models holds data other than auth related data.
    Holds information of user.

    ********************* Model Fields *********************
        PK                  - id
        Unique              - uuid, phone_number, keycloak_id
        FK                  - created_by, modified_by
        Datetime            - created, modified
        Boolean             - is_active
        CharField           - keycloak_id, name, last_name, password
        EmailField          - email
        PhoneNumberField    - phone_number
    """

    USERNAME_FIELD = "phone_number"
    REQUIRED_FIELDS = []
    objects = UserManager()

    first_name = None
    last_name = None
    username = None

    keycloak_id = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, unique=True)
    email = models.EmailField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    profile_picture = models.ForeignKey(
        UserProfilePicture, on_delete=models.DO_NOTHING, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG
    )
    phone_number = AppPhoneNumberField(unique=True)
    password = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    name = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    user_type = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH, choices=UserTypeChoices.values, default=UserTypeChoices.customer
    )
    user_role = models.ForeignKey(
        "access.UserRole",
        on_delete=models.SET_NULL,
        **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    )
    date_of_birth = models.DateField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    is_lead = models.BooleanField(default=True)
    lead_type = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH, choices=LeadTypeChoice.values, default=LeadTypeChoice.app_login
    )
    l2c_converted_on = models.DateTimeField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    coin = models.PositiveIntegerField(default=0)
    referral_code = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH, unique=True, **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG
    )

    def __str__(self):
        return str(self.phone_number)

    def convert_lead_to_customer(self):
        """
        Convert a lead user to a customer.

        This method checks if the user is currently marked as a lead (`is_lead`).
        If so, it updates the `is_lead` flag to `False`, records the conversion
        timestamp in `l2c_converted_on`, and saves the updated user instance.
        """

        from apps.reward.config import LedgerTransactionChoices, LedgerTypeChoices
        from apps.reward.models import CoinLedger, Referral

        if self.is_lead:
            self.is_lead = False
            self.l2c_converted_on = timezone.now()
            reward = Referral.objects.get_or_none(referred_user=self)
            if reward and not reward.rewarded:
                bonus = settings.REFERRAL_BONUS
                reward.rewarded = True
                ledger = CoinLedger.objects.create(
                    user=reward.referrer_user,
                    type=LedgerTypeChoices.credit,
                    transaction=LedgerTransactionChoices.referral_bonus,
                    coin=bonus,
                )
                ledger.update_coin()
                reward.rewarded_coin = bonus
                reward.save()

            self.save()
