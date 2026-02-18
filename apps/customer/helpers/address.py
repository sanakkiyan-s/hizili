from django.conf import settings

from apps.common.utils import haversine_distance
from apps.customer.models import AddressBook
from apps.kitchen.models import Kitchen


def is_kitchen_available_nearby(latitude, longitude):
    """
    Returns True if there's any kitchen available near the given coordinates.

    Args:
        latitude (float): Latitude of the current location.
        longitude (float): Longitude of the current location.

    Returns:
        bool: True if a nearby kitchen exists, False otherwise.
    """

    RADIUS_KM = settings.RADIUS_KM

    for kitchen in Kitchen.objects.only("latitude", "longitude"):
        if haversine_distance(latitude, longitude, kitchen.latitude, kitchen.longitude) <= RADIUS_KM:
            return True
    return False


def get_existing_address(user, latitude, longitude, radius_m=100):
    """
    Returns the ID of an existing address within `radius_m` meters for the user,
    or None if none found.
    """
    addresses = AddressBook.objects.filter(user=user)

    for address in addresses:
        distance = haversine_distance(latitude, longitude, address.latitude, address.longitude)
        if (distance * 1000) <= radius_m:
            return address
    return None
