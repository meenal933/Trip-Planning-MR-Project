import os
import requests
from dotenv import load_dotenv

load_dotenv()

GEOAPIFY_API_KEY = os.getenv("GEOAPIFY_API_KEY")

if not GEOAPIFY_API_KEY:
    raise ValueError("GEOAPIFY_API_KEY not found in .env")


def geocode_place(place_name: str):
    """
    Convert a place name into latitude and longitude
    using Geoapify Geocoding API.
    """

    url = "https://api.geoapify.com/v1/geocode/search"

    params = {
        "text": place_name,
        "format": "json",
        "limit": 1,
        "filter": "countrycode:in",
        "apiKey": GEOAPIFY_API_KEY
    }

    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()

    data = response.json()

    results = data.get("results", [])

    if not results:
        return None

    result = results[0]

    return {
        "name": result.get("formatted"),
        "latitude": result.get("lat"),
        "longitude": result.get("lon"),
        "place_id": result.get("place_id")
    }


if __name__ == "__main__":
    result = geocode_place("Victoria Memorial")

    if result:
        print(result)
    else:
        print("Place not found")