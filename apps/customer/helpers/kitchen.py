from django.conf import settings
from django.db.models import F
from django.db.models.functions import ACos, Cos, Radians, Sin

from apps.customer.models import UserCurrentLocation
from apps.kitchen.models import Kitchen


def get_nearest_kitchen(user=None, lat=None, long=None):
    """
    Returns the nearest kitchen to the given location within a circular radius.
    """

    RADIUS_KM = settings.RADIUS_KM
    EARTH_RADIUS_KM = 6371.0

    if user:
        current_location = UserCurrentLocation.objects.only("latitude", "longitude").filter(user=user).first()
        if current_location:
            latitude = current_location.latitude
            longitude = current_location.longitude
        elif not lat or not long:
            return None
    elif lat and long:
        latitude = lat
        longitude = long
    else:
        return None

    # Haversine distance expression in ORM
    distance_expr = (
        ACos(
            Cos(Radians(latitude)) * Cos(Radians(F("latitude"))) * Cos(Radians(F("longitude")) - Radians(longitude))
            + Sin(Radians(latitude)) * Sin(Radians(F("latitude")))
        )
        * EARTH_RADIUS_KM
    )

    kitchens = (
        Kitchen.objects.filter(kitchen_user__is_active=True)
        .annotate(distance=distance_expr)
        .filter(distance__lte=RADIUS_KM)
        .order_by("distance")
        .only("id", "latitude", "longitude", "is_open", "kitchen_user_id")
    )

    if nearest_open_kitchen := kitchens.filter(is_open=True):
        return nearest_open_kitchen.first()

    return kitchens.first()


def get_kitchen_open_status(user=None, lat=None, long=None):
    """
    Determines whether the nearest kitchen to the given user and location is open.
    """

    kitchen = get_nearest_kitchen(user=user, lat=lat, long=long)

    if kitchen:
        return kitchen.is_open

    return False
