from .fact_lookup import find_travel_fact, find_place_fact
from .routing import get_travel_time
from .place_details import get_place_details
from .save_facts import save_travel_fact, save_place_fact


def get_travel_fact(origin, destination, mode="drive"):
    """
    Get travel fact from local database.
    If missing, retrieve it from Geoapify and save it.
    """

    # 1. Check local database
    fact = find_travel_fact(origin, destination, mode)

    if fact:
        print("Travel fact found in facts.json")
        return fact

    # 2. Fact not found: call API
    print("Travel fact not found. Calling Geoapify...")

    if mode != "drive":
        raise ValueError(
            "Currently, only driving routes are supported by this function."
        )

    fact = get_travel_time(origin, destination)

    # 3. Save retrieved fact
    save_travel_fact(fact)

    print("Travel fact saved to facts.json")

    # 4. Return fact
    return fact


def get_place_fact(place_name):
    """
    Get place fact from local database.
    If missing, retrieve it from Geoapify and save it.
    """

    # 1. Check local database
    fact = find_place_fact(place_name)

    if fact:
        print("Place fact found in facts.json")
        return fact

    # 2. Fact not found: call API
    print("Place fact not found. Calling Geoapify...")

    fact = get_place_details(place_name)

    # 3. Save retrieved fact
    save_place_fact(fact)

    print("Place fact saved to facts.json")

    # 4. Return fact
    return fact


if __name__ == "__main__":
    travel = get_travel_fact("Bengaluru", "Mysuru")
    print("\nTravel:", travel)

    place = get_place_fact("Victoria Memorial, Kolkata")
    print("\nPlace:", place)