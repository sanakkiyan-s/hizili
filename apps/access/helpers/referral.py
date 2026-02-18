import base64
import hashlib
import uuid

from django.conf import settings

from apps.access.models import User


def generate_referral_code(phone_number):
    """
    Generate a unique referral code based on a phone number.
    Returns:
        str: A 6-character uppercase alphanumeric referral code.
    """

    while True:
        raw = f"{phone_number}{uuid.uuid4().hex}"
        hash_digest = hashlib.sha256(raw.encode()).digest()
        base64_encoded = base64.urlsafe_b64encode(hash_digest).decode()
        code = "".join(filter(str.isalnum, base64_encoded))[:6].upper()

        if not User.objects.filter(referral_code=code).exists():
            return code


def get_referral_link(user):
    """
    Generates a referral URL for a given user.
    """

    base_url = settings.APP_URL

    if hasattr(user, "referral_code") and user.referral_code:
        return f"{base_url}invite/{user.referral_code}"
    return f"{base_url}"
