import os
import requests
from dotenv import load_dotenv

from .geocoding import geocode_place

load_dotenv()

GEOAPIFY_API_KEY = os.getenv("GEOAPIFY_API_KEY")

if not GEOAPIFY_API_KEY:
    raise ValueError("GEOAPIFY_API_KEY not found in .env")


def get_travel_time(origin_name: str, destination_name: str):
    """
    Get driving distance and duration between two places
    using Geoapify Routing API.
    """

    # 1. Get coordinates for origin and destination
    origin = geocode_place(origin_name)
    destination = geocode_place(destination_name)

    if not origin or not destination:
        raise ValueError("Could not geocode origin or destination")

    # 2. Geoapify routing API
    url = "https://api.geoapify.com/v1/routing"

    # Geoapify expects latitude,longitude for each waypoint
    waypoints = (
        f"{origin['latitude']},{origin['longitude']}|"
        f"{destination['latitude']},{destination['longitude']}"
    )

    params = {
        "waypoints": waypoints,
        "mode": "drive",
        "apiKey": GEOAPIFY_API_KEY
    }

    # 3. Make API request
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()

    data = response.json()

    features = data.get("features", [])

    if not features:
        raise ValueError("No route found")

    properties = features[0]["properties"]

    # 4. Extract route information
    duration_seconds = properties.get("time")
    distance_meters = properties.get("distance")

    if duration_seconds is None or distance_meters is None:
        raise ValueError("Route duration or distance missing")

    return {
        "origin": origin["name"],
        "destination": destination["name"],
        "mode": "drive",
        "duration_minutes": round(duration_seconds / 60, 2),
        "distance_km": round(distance_meters / 1000, 2),
        "source": "Geoapify Routing API"
    }


if __name__ == "__main__":
    result = get_travel_time("Bengaluru", "Mysuru")

    print(result)