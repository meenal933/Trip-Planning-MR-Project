from datetime import datetime, timedelta

from opening_hours import OpeningHours


def check_activity_opening_hours(activity, place_fact):
    """
    Check whether an activity is scheduled entirely within
    the place's opening hours.

    Parameters
    ----------
    activity : dict
        Activity extracted from the itinerary.

    place_fact : dict
        Place information retrieved from facts.json.

    Returns
    -------
    dict
        Opening-hours verification result.
    """

    # --------------------------------------------------
    # 1. Check whether opening-hours information exists
    # --------------------------------------------------

    if not place_fact:
        return {
            "status": "unknown",
            "satisfied": None,
            "reason": "No place fact found."
        }

    opening_hours_raw = place_fact.get("opening_hours_raw")

    if not opening_hours_raw:
        return {
            "status": "unknown",
            "satisfied": None,
            "reason": "Opening hours are unavailable."
        }

    # --------------------------------------------------
    # 2. Parse the opening-hours rules
    # --------------------------------------------------

    try:
        opening_hours = OpeningHours(opening_hours_raw)

    except Exception as e:
        return {
            "status": "unknown",
            "satisfied": None,
            "reason": f"Could not parse opening hours: {e}"
        }

    # --------------------------------------------------
    # 3. Get the activity's scheduled time
    # --------------------------------------------------

    try:
        activity_date = activity["date"]
        start_time = activity["start_time"]
        end_time = activity["end_time"]

        start_datetime = datetime.strptime(
            f"{activity_date} {start_time}",
            "%Y-%m-%d %H:%M"
        )

        end_datetime = datetime.strptime(
            f"{activity_date} {end_time}",
            "%Y-%m-%d %H:%M"
        )

        # Handle activities that cross midnight
        if end_datetime <= start_datetime:
            end_datetime += timedelta(days=1)

    except (KeyError, ValueError) as e:
        return {
            "status": "unknown",
            "satisfied": None,
            "reason": f"Invalid activity date or time: {e}"
        }

    # --------------------------------------------------
    # 4. Check the entire activity interval
    # --------------------------------------------------

    current_time = start_datetime

    while current_time < end_datetime:

        if not opening_hours.is_open(current_time):
            return {
                "status": "violation",
                "satisfied": False,
                "reason": (
                    f"Place is closed at "
                    f"{current_time.strftime('%Y-%m-%d %H:%M')}"
                ),
                "activity_name": activity.get("name"),
                "place_name": place_fact.get("name"),
                "opening_hours": opening_hours_raw
            }

        current_time += timedelta(minutes=1)

    # --------------------------------------------------
    # 5. Activity is within opening hours
    # --------------------------------------------------

    return {
        "status": "satisfied",
        "satisfied": True,
        "reason": "Activity falls within opening hours.",
        "activity_name": activity.get("name"),
        "place_name": place_fact.get("name"),
        "opening_hours": opening_hours_raw
    }
if __name__ == "__main__":

    activity = {
        "name": "Visit Mysore Palace",
        "location": "Mysore Palace",
        "date": "2026-11-30",
        "start_time": "10:00",
        "end_time": "11:30"
    }

    place_fact = {
        "name": "Mysore Palace",
        "opening_hours_raw": (
            "Mo-Sa 10:00-17:30; Su 10:00-17:30"
        )
    }

    result = check_activity_opening_hours(
        activity,
        place_fact
    )

    print(result)