import json
from pathlib import Path

FACTS_FILE = Path(__file__).parent / "facts.json"


def load_facts():
    if not FACTS_FILE.exists():
        return {
            "travel": [],
            "places": []
        }

    with open(FACTS_FILE, "r", encoding="utf-8") as f:
        facts = json.load(f)

    # Ensure both sections exist
    facts.setdefault("travel", [])
    facts.setdefault("places", [])

    return facts


def save_facts(facts):
    with open(FACTS_FILE, "w", encoding="utf-8") as f:
        json.dump(facts, f, indent=4, ensure_ascii=False)


def save_travel_fact(travel_fact):
    facts = load_facts()

    # Avoid duplicate route entries
    existing_index = next(
        (
            i for i, route in enumerate(facts["travel"])
            if route.get("origin") == travel_fact.get("origin")
            and route.get("destination") == travel_fact.get("destination")
            and route.get("mode") == travel_fact.get("mode")
        ),
        None
    )

    if existing_index is not None:
        facts["travel"][existing_index] = travel_fact
    else:
        facts["travel"].append(travel_fact)

    save_facts(facts)


def save_place_fact(place_fact):
    facts = load_facts()

    # Avoid duplicate place entries using place_id
    existing_index = next(
        (
            i for i, place in enumerate(facts["places"])
            if place.get("place_id") == place_fact.get("place_id")
        ),
        None
    )

    if existing_index is not None:
        facts["places"][existing_index] = place_fact
    else:
        facts["places"].append(place_fact)

    save_facts(facts)


if __name__ == "__main__":
    from routing import get_travel_time
    from place_details import get_place_details

    # Retrieve and save travel information
    route = get_travel_time("Bengaluru", "Mysuru")
    save_travel_fact(route)

    # Retrieve and save place information
    place = get_place_details("Alipur zoo")
    save_place_fact(place)

    print("Travel and place facts saved to facts.json")