import os
import requests
from datetime import datetime, timezone
from dotenv import load_dotenv

from .geocoding import geocode_place

load_dotenv()

GEOAPIFY_API_KEY = os.getenv("GEOAPIFY_API_KEY")

if not GEOAPIFY_API_KEY:
    raise ValueError("GEOAPIFY_API_KEY not found in .env")


def get_place_details(place_name: str):
    """
    Retrieve place details, including opening hours,
    using Geoapify Place Details API.
    """

    # 1. Geocode the place to get its Geoapify place ID
    place = geocode_place(place_name)

    if not place:
        raise ValueError(f"Could not find place: {place_name}")

    place_id = place.get("place_id")

    if not place_id:
        raise ValueError("Place ID missing from geocoding result")

    # 2. Call Geoapify Place Details API
    url = "https://api.geoapify.com/v2/place-details"

    params = {
        "id": place_id,
        "apiKey": GEOAPIFY_API_KEY,
        "lang": "en"
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()

    data = response.json()

    # 3. Find the details feature
    features = data.get("features", [])

    details = next(
        (
            feature.get("properties", {})
            for feature in features
            if feature.get("properties", {}).get("feature_type") == "details"
        ),
        {}
    )

    if not details:
        raise ValueError("Place details not found")

    # 4. Extract opening hours
    opening_hours = details.get("opening_hours")

    return {
        "name": details.get("name") or place.get("name"),
        "place_id": place_id,
        "opening_hours_raw": opening_hours,
        "opening_hours_available": opening_hours is not None,
        "source": "Geoapify Place Details API",
        "retrieved_at": datetime.now(timezone.utc).isoformat()
    }


if __name__ == "__main__":
    result = get_place_details("Victoria Memorial")

    print(result)