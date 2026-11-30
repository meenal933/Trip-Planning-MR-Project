import json
from pathlib import Path

from solver.itinerary_mapper import extract_activities
from solver.opening_hours_checker import (
    check_activity_opening_hours
)

from fact_acquisition.fact_service import get_place_fact


def verify_opening_hours(itinerary_data):
    """
    Verify itinerary activities against real-world opening hours.

    Uses fact_service.py to:
    1. Look up facts.json
    2. Call Geoapify if the fact is missing
    3. Save the newly retrieved fact
    """

    activities = extract_activities(
        itinerary_data["final_itinerary"]
    )

    results = []

    # Cache facts within this run to avoid repeated lookups
    place_cache = {}

    for activity in activities:

        # Skip transport activities
        if activity.get("category") == "transport":
            continue

        location = activity.get("location", "").strip()

        if not location:
            results.append({
                "activity_name": activity.get("name"),
                "status": "unknown",
                "satisfied": None,
                "reason": "Activity location is missing."
            })
            continue

        # --------------------------------------------
        # Retrieve place fact through fact_service.py
        # --------------------------------------------

        if location not in place_cache:
            try:
                print(f"\nRetrieving place fact: {location}")

                place_cache[location] = get_place_fact(location)

            except Exception as e:
                print(f"Could not retrieve place fact: {e}")
                place_cache[location] = None

        place_fact = place_cache[location]

        # --------------------------------------------
        # Check opening hours
        # --------------------------------------------

        result = check_activity_opening_hours(
            activity,
            place_fact
        )

        results.append(result)

    return results


if __name__ == "__main__":

    itinerary_path = "/home/ishita/MachineReasoning/sample_data/itinerary_Paris,_France.json"

    with open(itinerary_path, "r", encoding="utf-8") as f:
        itinerary_data = json.load(f)

    results = verify_opening_hours(itinerary_data)

    report = {
        "opening_hours_results": results,
        "total_checked": len(results),
        "satisfied": sum(
            r.get("satisfied") is True for r in results
        ),
        "violations": sum(
            r.get("satisfied") is False for r in results
        ),
        "unknown": sum(
            r.get("satisfied") is None for r in results
        )
    }

    output_path = Path("opening_hours_report.json")

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=4, ensure_ascii=False)

    print("\nOpening Hours Verification Report")
    print(json.dumps(report, indent=4, ensure_ascii=False))

    print(f"\nReport saved to: {output_path}")