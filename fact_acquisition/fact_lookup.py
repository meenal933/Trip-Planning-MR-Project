import json
from pathlib import Path

FACTS_FILE = Path(__file__).parent / "facts.json"


def load_facts():
    if not FACTS_FILE.exists() or FACTS_FILE.stat().st_size == 0:
        return {
            "travel": [],
            "places": []
        }

    with open(FACTS_FILE, "r", encoding="utf-8") as f:
        facts = json.load(f)

    facts.setdefault("travel", [])
    facts.setdefault("places", [])

    return facts


def find_travel_fact(origin, destination, mode="drive"):
    """
    Find a saved travel fact by origin, destination, and mode.
    """

    facts = load_facts()

    origin = origin.lower()
    destination = destination.lower()

    for route in facts["travel"]:
        saved_origin = route.get("origin", "").lower()
        saved_destination = route.get("destination", "").lower()
        saved_mode = route.get("mode", "").lower()

        if (
            origin in saved_origin
            and destination in saved_destination
            and mode.lower() == saved_mode
        ):
            return route

    return None


def find_place_fact(place_name):
    """
    Find saved place information, including opening hours.
    """

    facts = load_facts()

    place_name = place_name.lower()

    for place in facts["places"]:
        saved_name = place.get("name", "").lower()

        if place_name in saved_name:
            return place

    return None


if __name__ == "__main__":
    route = find_travel_fact("Bengaluru", "Mysuru")

    if route:
        print("Travel fact:")
        print(route)
    else:
        print("No saved travel fact found.")

    place = find_place_fact("Mysore Palace")

    if place:
        print("\nPlace fact:")
        print(place)
    else:
        print("No saved place fact found.")