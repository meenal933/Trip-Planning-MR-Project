from schemas.proposition_schema import PropositionCollection


sample_data = {
    "propositions": [
        {
            "id": "P1",
            "type": "ordering",
            "subject": "museum",
            "object": "park",
            "relation": "before",
            "source_requirement": "Visit museum before park"
        },
        {
            "id": "P2",
            "type": "time_window",
            "activity": "museum",
            "start_after": "10:00",
            "source_requirement": "Visit museum after 10 AM"
        },
        {
            "id": "P3",
            "type": "travel_duration",
            "from_activity": "museum",
            "to_activity": "park",
            "min_duration": 30,
            "source_requirement": "Allow 30 minutes for travel"
        },
        {
            "id": "P4",
            "type": "activity_duration",
            "activity": "zoo",
            "min_duration": 120,
            "unit": "minutes",
            "source_requirement": "Spend at least two hours at the zoo"
        }
    ]
}


result = PropositionCollection.model_validate(sample_data)

print("Validation successful!")

for proposition in result.propositions:
    print(proposition)