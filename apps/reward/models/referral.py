from django.db import models

from apps.access.models import User
from apps.common.models import COMMON_CHAR_FIELD_MAX_LENGTH, BaseModel


class Referral(BaseModel):
    """
    A model for store referral detail

    ********************* Model Fields *********************
        PK          - id
        Unique      - uuid
        FK          - created_by, modified_by, referrer_user, referred_user
        Datetime    - created, modified
        Character   - referral_code
        Boolean     - rewarded

        referrer_user -> The user who referred (invited) another user.
        referred_user -> The user who was referred (invited) by someone else.

    """

    referrer_user = models.ForeignKey(User, related_name="related_referrals_made", on_delete=models.CASCADE)
    referred_user = models.OneToOneField(User, related_name="related_referred_by", on_delete=models.CASCADE)
    referral_code = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH)
    rewarded = models.BooleanField(default=False)
    rewarded_coin = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.referred_user} was referred by {self.referrer_user}"
