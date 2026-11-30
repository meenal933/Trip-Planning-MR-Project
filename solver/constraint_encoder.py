from z3 import *


def check_ordering(start_a, end_a, start_b, end_b, relation):
    solver = Solver()

    # Create Z3 variables
    a_start = Int("a_start")
    a_end = Int("a_end")
    b_start = Int("b_start")
    b_end = Int("b_end")

    # Fix variables to the actual itinerary times
    solver.add(a_start == start_a)
    solver.add(a_end == end_a)
    solver.add(b_start == start_b)
    solver.add(b_end == end_b)

    # Ensure valid activity durations
    solver.add(a_start < a_end)
    solver.add(b_start < b_end)

    # Check ordering
    if relation == "before":
        solver.add(a_end <= b_start)
    elif relation == "after":
        solver.add(b_end <= a_start)
    else:
        raise ValueError("Invalid relation")

    return solver.check() == sat

def check_time_window(
    start_time,
    end_time,
    start_after=None,
    start_before=None,
    end_after=None,
    end_before=None
):
    solver = Solver()

    activity_start = Int("activity_start")
    activity_end = Int("activity_end")

    # Fix the variables to the generated itinerary
    solver.add(activity_start == start_time)
    solver.add(activity_end == end_time)

    # Valid activity duration
    solver.add(activity_start < activity_end)

    # Apply time-window conditions
    if start_after is not None:
        solver.add(activity_start >= start_after)

    if start_before is not None:
        solver.add(activity_start <= start_before)

    if end_after is not None:
        solver.add(activity_end >= end_after)

    if end_before is not None:
        solver.add(activity_end <= end_before)

    return solver.check() == sat


def check_no_overlap(start_a, end_a, start_b, end_b):
    solver = Solver()

    a_start = Int("a_start")
    a_end = Int("a_end")
    b_start = Int("b_start")
    b_end = Int("b_end")

    # Fix actual itinerary times
    solver.add(a_start == start_a)
    solver.add(a_end == end_a)
    solver.add(b_start == start_b)
    solver.add(b_end == end_b)

    # Valid activity durations
    solver.add(a_start < a_end)
    solver.add(b_start < b_end)

    # Activities must not overlap
    solver.add(
        Or(
            a_end <= b_start,
            b_end <= a_start
        )
    )

    return solver.check() == sat

def check_travel_duration(
    end_a,
    start_b,
    min_duration
):
    solver = Solver()

    activity_a_end = Int("activity_a_end")
    activity_b_start = Int("activity_b_start")

    # Fix actual itinerary times
    solver.add(activity_a_end == end_a)
    solver.add(activity_b_start == start_b)

    # Minimum travel time
    solver.add(
        activity_b_start >= activity_a_end + min_duration
    )

    return solver.check() == sat

def check_activity_duration(
    start_time,
    end_time,
    min_duration=None,
    max_duration=None
):
    solver = Solver()

    activity_start = Int("activity_start")
    activity_end = Int("activity_end")

    # Fix actual itinerary times
    solver.add(activity_start == start_time)
    solver.add(activity_end == end_time)

    solver.add(activity_start < activity_end)

    if min_duration is not None:
        solver.add(
            activity_end - activity_start >= min_duration
        )

    if max_duration is not None:
        solver.add(
            activity_end - activity_start <= max_duration
        )

    return solver.check() == sat

if __name__ == "__main__":

    # Museum: 10 AM - 11:30 AM
    # Park: 12 PM - 2 PM
    # Check if there is sufficient travel time between the museum and the park
    result = check_activity_duration(
        start_time=600,
        end_time=720,
        min_duration=120
    )

    print("Activity duration satisfied:", result)
