import json
from pathlib import Path
from datetime import datetime 
from solver.constraint_encoder import check_ordering, check_time_window, check_activity_duration, check_no_overlap, check_travel_duration

def datetime_to_absolute_minutes(dt):
    return (
        dt.date().toordinal() * 1440
        + dt.hour * 60
        + dt.minute
    )
def load_itinerary(file_path):

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    # Extract the actual itinerary object
    ITINERARY_VARIANT = "with_context"

    if "itineraries" in data:

        selected_itinerary = data[
            "itineraries"
        ][ITINERARY_VARIANT]["final_itinerary"]

    elif "final_itinerary" in data:

        selected_itinerary = data["final_itinerary"]

    else:

        selected_itinerary = data

    return selected_itinerary


def extract_activities(itinerary_data):

    activities = []

    # Iterate through every day
    for day_data in itinerary_data["itinerary"]:

        day_number = day_data["day"]
        date = day_data["date"]

        # Extract activities for that day
        for activity in day_data["activities"]:

            activity_info = {
                "activity_id": activity["activity_id"],
                "name": activity["name"],
                "location": activity["location"],
                "day": day_number,
                "date": date,
                "start_time": activity["start_time"],
                "end_time": activity["end_time"],
                "duration_minutes": activity["duration_minutes"],
                "category": activity["category"]
            }

            activities.append(activity_info)

    return activities

def build_activity_lookup(activities):

    activity_by_id = {}
    activity_by_name = {}

    for activity in activities:

        activity_id = activity["activity_id"]
        activity_name = activity["name"].strip().lower()

        activity_by_id[activity_id] = activity

        # Multiple sessions can have the same name.
        activity_by_name.setdefault(activity_name, []).append(activity)

    return activity_by_id, activity_by_name


def convert_to_datetime(activity):

    start_datetime = datetime.strptime(
        f"{activity['date']} {activity['start_time']}",
        "%Y-%m-%d %H:%M"
    )

    end_datetime = datetime.strptime(
        f"{activity['date']} {activity['end_time']}",
        "%Y-%m-%d %H:%M"
    )

    return start_datetime, end_datetime

def calculate_duration(activity):

    start, end = convert_to_datetime(activity)

    duration = (end - start).total_seconds() / 60

    return int(duration)

def convert_to_minutes(time_string):

    hours, minutes = map(int, time_string.split(":"))

    return hours * 60 + minutes

def find_matching_activities(activity_by_name, query):

    query = query.strip().lower()

    matches = []

    for activity_name, activities in activity_by_name.items():

        # Match exact name or partial name
        if query == activity_name or activity_name.find(query) != -1:

            matches.extend(activities)

    # Remove duplicate activities using activity_id
    unique_matches = {}

    for activity in matches:
        unique_matches[activity["activity_id"]] = activity

    return list(unique_matches.values())

def map_ordering_proposition(proposition, activity_by_name):

    subject = proposition["subject"]
    object_ = proposition["object"]

    subject_matches = find_matching_activities(
        activity_by_name, subject
    )

    object_matches = find_matching_activities(
        activity_by_name, object_
    )

    return {
        "proposition_id": proposition["id"],
        "type": proposition["type"],
        "relation": proposition["relation"],
        "subject_matches": subject_matches,
        "object_matches": object_matches
    }

def map_time_window_proposition(proposition, activity_by_name):

    activity_name = proposition["activity"]

    matches = find_matching_activities(
        activity_by_name,
        activity_name
    )

    return {
        "proposition_id": proposition["id"],
        "type": proposition["type"],
        "activity": activity_name,
        "matches": matches,
        "start_after": proposition.get("start_after"),
        "start_before": proposition.get("start_before"),
        "end_after": proposition.get("end_after"),
        "end_before": proposition.get("end_before")
    }

def map_activity_duration_proposition(proposition, activity_by_name):

    activity_name = proposition["activity"]

    matches = find_matching_activities(
        activity_by_name,
        activity_name
    )

    return {
        "proposition_id": proposition["id"],
        "type": proposition["type"],
        "activity": activity_name,
        "matches": matches,
        "min_duration": proposition.get("min_duration"),
        "max_duration": proposition.get("max_duration")
    }

def map_no_overlap_proposition(proposition, activity_by_name):

    activity_names = proposition.get("activities", [])

    matches = []

    for activity_name in activity_names:
        activities = find_matching_activities(
            activity_by_name,
            activity_name
        )

        matches.append({
            "activity_name": activity_name,
            "activities": activities
        })

    return {
        "proposition_id": proposition["id"],
        "type": proposition["type"],
        "matches": matches
    }

def map_travel_duration_proposition(proposition, activity_by_name):

    from_activity = proposition["from_activity"]
    to_activity = proposition["to_activity"]

    from_matches = find_matching_activities(
        activity_by_name,
        from_activity
    )

    to_matches = find_matching_activities(
        activity_by_name,
        to_activity
    )

    return {
        "proposition_id": proposition["id"],
        "type": proposition["type"],
        "from_activity": from_activity,
        "to_activity": to_activity,
        "from_matches": from_matches,
        "to_matches": to_matches,
        "min_duration": proposition["min_duration"],
        "unit": proposition["unit"]
    }

def map_must_visit_proposition(proposition, activity_by_name):

    activity_name = proposition["activity"]

    matches = find_matching_activities(
        activity_by_name,
        activity_name
    )

    return {
        "proposition_id": proposition["id"],
        "type": proposition["type"],
        "activity": activity_name,
        "matches": matches
    }

def verify_mapped_ordering(mapped_proposition):

    subject_matches = mapped_proposition["subject_matches"]
    object_matches = mapped_proposition["object_matches"]

    relation = mapped_proposition["relation"]

    results = []

    for subject in subject_matches:
        for object_ in object_matches:

            subject_start, subject_end = convert_to_datetime(subject)
            object_start, object_end = convert_to_datetime(object_)

            subject_start = datetime_to_absolute_minutes(subject_start)
            subject_end = datetime_to_absolute_minutes(subject_end)

            object_start = datetime_to_absolute_minutes(object_start)
            object_end = datetime_to_absolute_minutes(object_end)

            is_satisfied = check_ordering(
                subject_start,
                subject_end,
                object_start,
                object_end,
                relation
            )

            results.append({
                "subject_activity": subject["activity_id"],
                "object_activity": object_["activity_id"],
                "satisfied": is_satisfied
            })

    return results

def verify_mapped_time_window(mapped_proposition):

    results = []

    for activity in mapped_proposition["matches"]:

        start_dt, end_dt = convert_to_datetime(activity)

        start_time = start_dt.hour * 60 + start_dt.minute
        end_time = end_dt.hour * 60 + end_dt.minute

        is_satisfied = check_time_window(
            start_time,
            end_time,
            start_after=(
                convert_to_minutes(mapped_proposition["start_after"])
                if mapped_proposition["start_after"] else None
            ),
            start_before=(
                convert_to_minutes(mapped_proposition["start_before"])
                if mapped_proposition["start_before"] else None
            ),
            end_after=(
                convert_to_minutes(mapped_proposition["end_after"])
                if mapped_proposition["end_after"] else None
            ),
            end_before=(
                convert_to_minutes(mapped_proposition["end_before"])
                if mapped_proposition["end_before"] else None
            )
        )

        results.append({
            "activity_id": activity["activity_id"],
            "activity_name": activity["name"],
            "start_time": activity["start_time"],
            "end_time": activity["end_time"],
            "satisfied": is_satisfied
        })

    return results

def verify_mapped_activity_duration(mapped_proposition):

    results = []

    for activity in mapped_proposition["matches"]:

        start_dt, end_dt = convert_to_datetime(activity)

        duration = int(
            (end_dt - start_dt).total_seconds() / 60
        )

        is_satisfied = check_activity_duration(
            start_time=0,
            end_time=duration,
            min_duration=mapped_proposition["min_duration"],
            max_duration=mapped_proposition["max_duration"]
        )

        results.append({
            "activity_id": activity["activity_id"],
            "activity_name": activity["name"],
            "actual_duration": duration,
            "min_duration": mapped_proposition["min_duration"],
            "max_duration": mapped_proposition["max_duration"],
            "satisfied": is_satisfied
        })

    return results

def verify_mapped_no_overlap(mapped_proposition):

    matches = mapped_proposition["matches"]

    if len(matches) != 2:
        return {
            "proposition_id": mapped_proposition["proposition_id"],
            "error": "No-overlap verification currently expects exactly two activity groups."
        }

    first_group = matches[0]["activities"]
    second_group = matches[1]["activities"]

    results = []

    for activity_a in first_group:
        for activity_b in second_group:

            start_a, end_a = convert_to_datetime(activity_a)
            start_b, end_b = convert_to_datetime(activity_b)

            start_a = datetime_to_absolute_minutes(start_a)
            end_a = datetime_to_absolute_minutes(end_a)

            start_b = datetime_to_absolute_minutes(start_b)
            end_b = datetime_to_absolute_minutes(end_b)

            is_satisfied = check_no_overlap(
                start_a,
                end_a,
                start_b,
                end_b
            )

            results.append({
                "activity_a": activity_a["activity_id"],
                "activity_b": activity_b["activity_id"],
                "satisfied": is_satisfied
            })

    return results

def verify_mapped_travel_duration(mapped_proposition):

    results = []

    min_duration = mapped_proposition["min_duration"]

    # Convert hours to minutes if needed
    if mapped_proposition["unit"] == "hours":
        min_duration = min_duration * 60

    for activity_a in mapped_proposition["from_matches"]:
        for activity_b in mapped_proposition["to_matches"]:

            _, end_a = convert_to_datetime(activity_a)
            start_b, _ = convert_to_datetime(activity_b)

            end_a = datetime_to_absolute_minutes(end_a)
            start_b = datetime_to_absolute_minutes(start_b)

            is_satisfied = check_travel_duration(
                end_a,
                start_b,
                min_duration
            )

            actual_gap = start_b - end_a

            results.append({
                "from_activity": activity_a["activity_id"],
                "to_activity": activity_b["activity_id"],
                "actual_gap_minutes": actual_gap,
                "required_travel_minutes": min_duration,
                "satisfied": is_satisfied
            })

    return results

def verify_mapped_must_visit(mapped_proposition):

    matches = mapped_proposition["matches"]

    required_activity = mapped_proposition["activity"]

    # The activity must appear at least once in the itinerary.
    is_satisfied = len(matches) > 0

    return [
        {
            "activity": required_activity,
            "found": is_satisfied,
            "matched_activities": [
                activity["name"]
                for activity in matches
            ],
            "satisfied": is_satisfied
        }
    ]

def verify_all_propositions(propositions, activity_by_name):

    proposition_reports = []

    for proposition in propositions:

        proposition_type = proposition["type"]
        proposition_id = proposition["id"]

        # ------------------------------------------------
        # 1. Ordering
        # ------------------------------------------------
        if proposition_type == "ordering":

            mapped = map_ordering_proposition(
                proposition,
                activity_by_name
            )

            results = verify_mapped_ordering(mapped)

        # ------------------------------------------------
        # 2. Time window
        # ------------------------------------------------
        elif proposition_type == "time_window":

            mapped = map_time_window_proposition(
                proposition,
                activity_by_name
            )

            results = verify_mapped_time_window(mapped)

        # ------------------------------------------------
        # 3. Activity duration
        # ------------------------------------------------
        elif proposition_type == "activity_duration":

            mapped = map_activity_duration_proposition(
                proposition,
                activity_by_name
            )

            results = verify_mapped_activity_duration(mapped)

        # ------------------------------------------------
        # 4. No overlap
        # ------------------------------------------------
        elif proposition_type == "no_overlap":

            mapped = map_no_overlap_proposition(
                proposition,
                activity_by_name
            )

            results = verify_mapped_no_overlap(mapped)

        # ------------------------------------------------
        # 5. Travel duration
        # ------------------------------------------------
        elif proposition_type == "travel_duration":

            mapped = map_travel_duration_proposition(
                proposition,
                activity_by_name
            )

            results = verify_mapped_travel_duration(mapped)


        # ------------------------------------------------
        # 6. Must visit
        # ------------------------------------------------
        elif proposition_type == "must_visit":

            mapped = map_must_visit_proposition(
                proposition,
                activity_by_name
            )

            results = verify_mapped_must_visit(mapped)

        # ------------------------------------------------
        # Unsupported proposition type
        # ------------------------------------------------
        else:

            proposition_reports.append({
                "proposition_id": proposition_id,
                "type": proposition_type,
                "status": "unsupported",
                "reason": "Unknown proposition type."
            })

            continue

        # ------------------------------------------------
        # Check whether mapping or verification failed
        # ------------------------------------------------
        if isinstance(results, dict) and "error" in results:

            proposition_reports.append({
                "proposition_id": proposition_id,
                "type": proposition_type,
                "status": "error",
                "reason": results["error"]
            })

            continue

        if not results:

            proposition_reports.append({
                "proposition_id": proposition_id,
                "type": proposition_type,
                "status": "error",
                "reason": "No matching activities found."
            })

            continue

        # ------------------------------------------------
        # Aggregate the individual checks
        # ------------------------------------------------
        satisfied = all(
            result.get("satisfied") is True
            for result in results
        )

        proposition_reports.append({
            "proposition_id": proposition_id,
            "type": proposition_type,
            "status": "satisfied" if satisfied else "violated",
            "checks": results
        })

    # ====================================================
    # Create the final summary
    # ====================================================

    satisfied_count = sum(
        report["status"] == "satisfied"
        for report in proposition_reports
    )

    violated_count = sum(
        report["status"] == "violated"
        for report in proposition_reports
    )

    error_count = sum(
        report["status"] in ["error", "unsupported"]
        for report in proposition_reports
    )

    if error_count > 0:
        overall_status = "verification_incomplete"
    elif violated_count > 0:
        overall_status = "violated"
    else:
        overall_status = "satisfied"

    return {
        "verification_status": overall_status,
        "total_propositions": len(propositions),
        "satisfied": satisfied_count,
        "violated": violated_count,
        "errors": error_count,
        "propositions": proposition_reports
    }


if __name__ == "__main__":

    file_path = "/home/ishita/MachineReasoning/sample_data/itinerary_Paris,_France.json"

    itinerary_data = load_itinerary(file_path)

    activities = extract_activities(itinerary_data)

    print("Total activities:", len(activities))
    activity_by_id, activity_by_name = build_activity_lookup(activities)

    propositions = [
    {
        "id": "P1",
        "type": "ordering",
        "subject": "Eiffel Tower",
        "object": "Louvre",
        "relation": "before"
    },
    {
        "id": "P2",
        "type": "time_window",
        "activity": "Lunch",
        "start_after": "13:00",
        "start_before": "14:00",
        "end_after": None,
        "end_before": None
    },
    {
        "id": "P3",
        "type": "activity_duration",
        "activity": "Eiffel Tower",
        "min_duration": 120,
        "max_duration": None
    }
    ]
    report = verify_all_propositions(
    propositions,
    activity_by_name
)

    print(report)
