import math

def battery_risk(level, hiking_hours):
    if level < 30 and hiking_hours > 2:
        return "🔋 CRITICAL: Battery low. Enable power saver."
    return None


def haversine(lat1, lon1, lat2, lon2):
    R = 6371000
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1-a))


def route_deviation(user_lat, user_lng, trail):
    if trail.latitude and trail.longitude:
        if haversine(user_lat, user_lng, trail.latitude, trail.longitude) > 50:
            return "⚠ Route deviation detected"
    return None


def emergency_check(speed, inactivity_minutes):
    if inactivity_minutes > 20 and speed < 0.3:
        return "🆘 Possible emergency detected"
    return None
