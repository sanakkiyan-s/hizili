import logging
import math

from apps.order.config import KitchenStatusChoices, OrderStatusChoices
from apps.uengage.helpers import UengageFlashService

logger = logging.getLogger(__name__)


def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculate the great-circle distance between two points on the Earth's surface
    using the Haversine formula.
    """

    # Radius of Earth in kilometers
    R = 6371.0

    # Convert degrees to radians
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    # Haversine formula
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))
    return R * c  # in kilometers


def estimate_time(distance_km, avg_speed_kmph=30):
    """Returns time in minutes"""
    return (distance_km / avg_speed_kmph) * 60


def estimate_delivery_time(order):
    """
    Estimates the total delivery time for an order in minutes.
    This function calculates the estimated delivery time based on the
    rider's location (if assigned) or assumes average conditions if
    the rider is not yet assigned. The calculation considers the
    distance between the rider, kitchen, and user, as well as an
    assignment delay for unassigned riders.
    """
    from apps.order.helpers import cancel_the_order

    if order.order_status in [
        OrderStatusChoices.delivered,
        OrderStatusChoices.cancelled,
        OrderStatusChoices.payment_failed,
        KitchenStatusChoices.cancelled,
    ]:
        return None

    # ASSIGNMENT_DELAY = 2  # minutes
    AVG_SPEED_KMPH = 10  # adjustable

    tracking_data = UengageFlashService().track_the_task(order) if order.tracking_id else None
    if tracking_data and tracking_data.get("data", {}).get("status_code") == "CANCELLED":
        cancel_the_order(order, "Delivery Pattern Not Available", is_uengage=True)
        return None
    logger.debug(tracking_data)
    kitchen_lat = order.kitchen.latitude
    kitchen_lon = order.kitchen.longitude
    user_lat = order.latitude
    user_lon = order.longitude
    if tracking_data and tracking_data.get("status", False):
        rider_lat = (
            float(tracking_data["data"].get("latitude"))
            if "data" in tracking_data and tracking_data["data"].get("latitude") not in [None, ""]
            else None
        )
        rider_lon = (
            float(tracking_data["data"].get("longitude"))
            if "data" in tracking_data and tracking_data["data"].get("longitude") not in [None, ""]
            else None
        )
    else:
        rider_lat = None
        rider_lon = None

    if rider_lat is None or rider_lon is None:
        # Rider not yet assigned
        # Estimate rider pickup and delivery together assuming average conditions
        # pickup_to_user_dist = haversine_distance(kitchen_lat, kitchen_lon, user_lat, user_lon)
        # return max(int(round(ASSIGNMENT_DELAY + estimate_time(pickup_to_user_dist, AVG_SPEED_KMPH))), 2)
        return 10
    else:
        # Rider assigned, calculate both segments

        if order.kitchen_status != KitchenStatusChoices.picked:
            rider_to_kitchen_dist = haversine_distance(rider_lat, rider_lon, kitchen_lat, kitchen_lon)
            kitchen_to_user_dist = haversine_distance(kitchen_lat, kitchen_lon, user_lat, user_lon)
            total_minutes = estimate_time(rider_to_kitchen_dist, AVG_SPEED_KMPH) + estimate_time(
                kitchen_to_user_dist, AVG_SPEED_KMPH
            )
            return max(min(int(round(total_minutes) + 4), 10), 2)
        elif order.order_status == OrderStatusChoices.preparing:
            rider_to_user = haversine_distance(rider_lat, rider_lon, user_lat, user_lon)
            rider_to_user_time = estimate_time((rider_to_user), AVG_SPEED_KMPH)
            return max(min(int(round(rider_to_user_time) + 3), 10), 2)
        else:
            rider_to_user = haversine_distance(rider_lat, rider_lon, user_lat, user_lon)
            rider_to_user_time = estimate_time((rider_to_user), AVG_SPEED_KMPH)
            return max(min(int(round(rider_to_user_time) + 2), 10), 2)
