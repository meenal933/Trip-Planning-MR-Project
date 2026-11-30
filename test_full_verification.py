import json

from extraction.proposition_extraction import extract_propositions

from solver.itinerary_mapper import (
    load_itinerary,
    extract_activities,
    build_activity_lookup,
    verify_all_propositions
)

from solver.real_world_fact_verification import verify_opening_hours


# ==========================================
# 1. USER REQUIREMENT
# ==========================================

user_requirements = (
    "Plan a 1 day trip to mysuru from bangalore . I want to visit the mysore palace at 9 am in morning and spend atleast 3 hrs there. After that  I want to reach the mysore zoo at  11 am ."
)


# ==========================================
# 2. EXTRACT PROPOSITIONS
# ==========================================

extraction_result = extract_propositions(user_requirements)

propositions = [
    proposition.model_dump()
    for proposition in extraction_result.propositions
]

print("\nExtracted propositions:")
print(json.dumps(propositions, indent=4))


# ==========================================
# 3. LOAD ITINERARY
# ==========================================

itinerary_data = load_itinerary(
    "/home/ishita/MachineReasoning/sample_data/itineraries_Mysuru__India_20261130_115454.json"
)


# ==========================================
# 4. SELECT ITINERARY VERSION
# ==========================================

# Choose either "with_context" or "without_context"

ITINERARY_VARIANT = "with_context"

if "itineraries" in itinerary_data:

    selected_itinerary = itinerary_data[
        "itineraries"
    ][ITINERARY_VARIANT]["final_itinerary"]

elif "final_itinerary" in itinerary_data:

    selected_itinerary = itinerary_data["final_itinerary"]

else:

    selected_itinerary = itinerary_data


# Normalize for real-world verification functions

real_world_itinerary = {
    "final_itinerary": selected_itinerary
}

print(f"\nSelected itinerary: {ITINERARY_VARIANT}")


# ==========================================
# 5. EXTRACT ACTIVITIES
# ==========================================

activities = extract_activities(selected_itinerary)

print("\nTotal activities:", len(activities))


# ==========================================
# 6. BUILD ACTIVITY LOOKUP
# ==========================================

activity_by_id, activity_by_name = build_activity_lookup(
    activities
)


# ==========================================
# 7. USER REQUIREMENT VERIFICATION
# ==========================================

print("\nRunning user requirement verification...")

user_verification = verify_all_propositions(
    propositions,
    activity_by_name
)

print("\nUser Requirement Verification:")
print(json.dumps(user_verification, indent=4))


# ==========================================
# 8. OPENING-HOURS VERIFICATION
# ==========================================

print("\nRunning opening-hours verification...")

opening_hours_results = verify_opening_hours(
    real_world_itinerary
)

print("\nOpening-Hours Verification:")
print(json.dumps(opening_hours_results, indent=4))


# ==========================================
# 9. CALCULATE SUMMARY
# ==========================================

def calculate_summary(results):

    return {
        "total_checked": len(results),

        "satisfied": sum(
            result.get("satisfied") is True
            for result in results
        ),

        "violations": sum(
            result.get("satisfied") is False
            for result in results
        ),

        "unknown": sum(
            result.get("satisfied") is None
            for result in results
        )
    }


opening_hours_summary = calculate_summary(
    opening_hours_results
)


# ==========================================
# 10. BUILD FINAL VERIFICATION REPORT
# ==========================================

real_world_verification = {

    "opening_hours": {
        "summary": opening_hours_summary,
        "details": opening_hours_results
    }

}


# Determine overall real-world status

if any(
    result.get("satisfied") is False
    for result in opening_hours_results
):

    overall_status = "violations_found"

elif any(
    result.get("satisfied") is None
    for result in opening_hours_results
):

    overall_status = "partially_verified"

else:

    overall_status = "real_world_checks_passed"


final_report = {

    "itinerary_variant": ITINERARY_VARIANT,

    "user_constraint_verification": user_verification,

    "real_world_verification": real_world_verification,

    "overall_real_world_status": overall_status

}


# ==========================================
# 11. SAVE FINAL REPORT
# ==========================================

with open(
    "verification_report_mysore.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        final_report,
        file,
        indent=4,
        ensure_ascii=False
    )


print("\n======================================")
print("       FINAL VERIFICATION REPORT")
print("======================================")

print(json.dumps(final_report, indent=4, ensure_ascii=False))

print("\nReport saved to verification_report.json")