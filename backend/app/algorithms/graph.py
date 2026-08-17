import math

EARTH_RADIUS_METERS = 6_371_000


def haversine_distance(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Great-circle distance in meters between two lat/lng points."""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lng2 - lng1)

    a = (
        math.sin(d_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return EARTH_RADIUS_METERS * c


def offset_latlng(origin_lat: float, origin_lng: float, dx_meters: float, dy_meters: float) -> tuple[float, float]:
    """Returns (lat, lng) for a point dx meters east and dy meters north of the origin."""
    d_lat = dy_meters / 111_320
    d_lng = dx_meters / (111_320 * math.cos(math.radians(origin_lat)))
    return origin_lat + d_lat, origin_lng + d_lng
