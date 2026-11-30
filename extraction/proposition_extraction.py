import os
import json

from groq import Groq
from dotenv import load_dotenv

from schemas.proposition_schema import ExtractionResult


load_dotenv()

# Initialize Groq client
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

MODEL = "openai/gpt-oss-120b"


SYSTEM_PROMPT = """
You are an expert requirement formalization assistant
for a trip planning system.

Your task is to extract atomic propositions from
natural-language travel requirements.

You must NOT generate a travel itinerary.

Extract individual requirements and represent each
as a structured proposition.

SUPPORTED PROPOSITION TYPES:

1. ordering:
   Represents the order between two activities.

   Fields:
   - id
   - type
   - subject
   - object
   - relation (before/after)
   - source_requirement

2. time_window:
   Represents restrictions on activity timings.

   Fields:
   - id
   - type
   - activity
   - start_after
   - start_before
   - end_after
   - end_before
   - source_requirement

3. no_overlap:
   Represents activities that must not overlap.

   Fields:
   - id
   - type
   - activities
   - scope (specified/all_activities)
   - source_requirement

4. travel_duration:
   Represents minimum travel time between activities.

   Fields:
   - id
   - type
   - from_activity
   - to_activity
   - min_duration
   - unit
   - source_requirement

5. activity_duration:
   Represents minimum or maximum duration
   of an activity.

   Fields:
   - id
   - type
   - activity
   - min_duration
   - max_duration
   - unit
   - source_requirement

6. must_visit:
    When the user requires visiting a place or performing
    an activity, extract a must_visit proposition.

Fields:
- id
- type: "must_visit"
- activity: the name of the required place or activity
- source_requirement: the original user requirement text


IMPORTANT RULES:

1. Extract every distinct requirement separately.
2. Assign unique sequential IDs: P1, P2, P3...
3. Preserve the original requirement text in
   source_requirement.
4. Do not invent requirements that the user
   did not specify.
5. Convert time expressions into 24-hour HH:MM format.
6. Convert durations into minutes.
7. Use null for optional fields that are not specified.
8. Do not generate an itinerary.
9. Do not silently discard ambiguous requirements.
10. If a requirement cannot be represented by the
    supported proposition types, report it separately
    rather than inventing a constraint.

AMBIGUITY AND UNSUPPORTED REQUIREMENTS:

1. Do not invent exact times or durations.

2. If the user says "morning", "afternoon",
   "evening", or "sometime later" without
   exact boundaries, do not invent time limits.

3. Put ambiguous requirements in the warnings list.

4. If a requirement cannot be represented using
   the six supported proposition types, put it
   in unsupported_requirements.

5. Do not silently discard any user requirement.

6. Continue extracting other requirements even
   when some requirements are ambiguous.

OUTPUT FORMAT:

Return ONLY a valid JSON object.

The structure MUST be:

{
    "propositions": [],

    "warnings": [
        {
            "source_requirement": "Original user requirement",
            "reason": "Explanation of ambiguity"
        }
    ],

    "unsupported_requirements": [
        {
            "source_requirement": "Original user requirement",
            "reason": "Why this requirement is unsupported"
        }
    ]
}

Every distinct user requirement must be accounted for.

If a requirement contains both:
- A supported component
- An unsupported component

Extract the supported component where possible,
and separately report the unsupported component.

Never silently discard a requirement.

For example:

"I want to visit a nice restaurant."

The activity "visit restaurant" may be preserved
as an activity, but the subjective preference
"nice" cannot be formalized using the current
constraint types.

Report this limitation in unsupported_requirements.

IMPORTANT:
- warnings MUST contain JSON objects, not strings.
- unsupported_requirements MUST contain JSON objects, not strings.
- Every warning must have source_requirement and reason.
- Every unsupported requirement must have source_requirement and reason.
- Return empty arrays when there are no warnings or unsupported requirements.

"""


def extract_propositions(user_requirements):

    response = client.chat.completions.create(

        model=MODEL,

        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": user_requirements
            }
        ],

        response_format={
            "type": "json_object"
        },

        temperature=0
    )

    response_text = response.choices[0].message.content

    # Convert JSON string into Python dictionary
    extracted_data = json.loads(response_text)

    # Validate using our existing Pydantic schema
    validated_data = ExtractionResult.model_validate(
        extracted_data
    )

    return validated_data


if __name__ == "__main__":

    user_input = """
    I want to visit the zoo after breakfast.
    Spend at least 2 hours at the zoo.
    Visit the aquarium before 5 PM.
    The zoo and aquarium should not overlap.
    """

    user_input1="""I am planning a one-day trip.
I want to visit the museum in the morning. 

Visit zoo after museum 

Spend at least two hours at the zoo.

I would also like to visit a good park.

Visit the zoo before the aquarium.

The aquarium must be finished before 6 PM.
"""

    result = extract_propositions(user_input1)

    print("\n========== EXTRACTED PROPOSITIONS ==========\n")

    print(
        json.dumps(
            result.model_dump(),
            indent=4
        )
    )