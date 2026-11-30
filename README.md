# Machine Reasoning for Intelligent Travel Itinerary Verification

## Overview

Machine Reasoning is a constraint-based verification system designed to evaluate whether a generated travel itinerary satisfies user-defined requirements.

The system uses Large Language Models (LLMs) to convert natural-language travel requirements into structured logical propositions. These propositions are validated using Pydantic schemas, mapped to itinerary activities, and checked using the Z3 constraint solver.

The system also integrates real-world information through Geoapify APIs to verify place details, opening hours, and driving travel durations.

The primary objective is to improve the reliability, consistency, and real-world feasibility of AI-generated travel itineraries through formal reasoning and verification.

## Key Features

### 1. LLM-Based Requirement Extraction
- Uses Groq API with the GPT-OSS-120B model.
- Extracts atomic requirements from natural-language inputs.
- Converts requirements into structured JSON propositions.
- Identifies ambiguous and unsupported requirements.
- Preserves original user requirements for traceability.

### 2. Structured Proposition Modeling

The system supports six proposition types:

| Proposition Type | Description |
|---|---|
| Ordering | Verifies the required order of activities. |
| Time Window | Checks activity start and end time restrictions. |
| No Overlap | Ensures specified activities do not overlap. |
| Travel Duration | Checks minimum travel time between activities. |
| Activity Duration | Validates minimum and maximum activity durations. |
| Must Visit | Checks whether required activities are included in the itinerary. |

Pydantic models validate the extracted propositions and enforce data consistency.

### 3. Constraint-Based Verification
- Uses the Z3 SMT solver for logical constraint checking.
- Verifies activity ordering.
- Checks time-window restrictions.
- Detects overlapping activities.
- Validates minimum travel-time requirements.
- Checks minimum and maximum activity durations.
- Maps extracted propositions to itinerary activities.

### 4. Real-World Fact Acquisition

Integrates Geoapify APIs to retrieve real-world information.

- **Geocoding:** Converts place names into geographical coordinates.
- **Place Details:** Retrieves place information and opening hours.
- **Routing:** Retrieves driving distance and estimated travel duration.
- **Fact Caching:** Stores retrieved information in a local JSON database (`facts.json`) to reduce repeated API requests.

### 5. Opening-Hours Verification
- Checks whether scheduled activities fall within actual place opening hours.
- Uses retrieved place information for verification.
- Identifies satisfied, violated, and unknown conditions.
- Handles unavailable opening-hours information.

### 6. Verification Reports

Generates structured JSON reports containing:
- User requirement verification results.
- Opening-hours verification results.
- Satisfied constraints.
- Violated constraints.
- Unknown or unavailable information.
- Overall real-world verification status.

## Project Architecture

```text
MachineReasoning-main/
│
├── extraction/
│   └── proposition_extraction.py
│
├── fact_acquisition/
│   ├── fact_lookup.py
│   ├── fact_service.py
│   ├── facts.json
│   ├── geocoding.py
│   ├── place_details.py
│   ├── routing.py
│   ├── save_facts.py
│   └── test_hours_parser.py
│
├── schemas/
│   └── proposition_schema.py
│
├── solver/
│   ├── constraint_encoder.py
│   ├── itinerary_mapper.py
│   ├── opening_hours_checker.py
│   ├── real_world_fact_verification.py
│   └── verify_ordering.py
│
├── sample_data/
│   ├── itinerary_Paris,_France.json
│   ├── itineraries_Kolkata__India_*.json
│   ├── itineraries_Mysuru__India_*.json
│   └── propositions.json
│
├── main.py
├── test_full_verification.py
├── requirements.txt
├── opening_hours_report.json
├── verification_report.json
└── verification_report_mysore.json
```

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Large Language Models | Groq API, GPT-OSS-120B |
| Constraint Solving | Z3 SMT Solver |
| Data Validation | Pydantic |
| API Integration | Geoapify APIs |
| Data Storage | JSON |
| Environment Management | Python-dotenv |
| Testing | Pytest |

## Installation and Setup

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd MachineReasoning-main
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment:

**macOS / Linux**

```bash
source venv/bin/activate
```

**Windows**

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

Install any additional dependencies imported by the project but not yet listed in `requirements.txt`, including `requests` and the opening-hours parsing library used by the implementation.

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
GEOAPIFY_API_KEY=your_geoapify_api_key
```

Obtain API keys from:

- Groq: https://console.groq.com/
- Geoapify: https://myprojects.geoapify.com/

**Important:** Never commit API keys or the `.env` file to GitHub.

## Running the Project

### 1. Validate Proposition Schemas

```bash
python main.py
```

This executes sample proposition validation using Pydantic.

### 2. Extract User Requirements

The `extract_propositions()` function in `extraction/proposition_extraction.py` accepts natural-language requirements and returns structured propositions, warnings, and unsupported requirements.

Example:

```python
from extraction.proposition_extraction import extract_propositions

requirements = """
Visit the museum before the park.
Spend at least two hours at the zoo.
The museum must be visited after 10 AM.
"""

result = extract_propositions(requirements)

print(result.model_dump())
```

### 3. Run the Integrated Verification Workflow

```bash
python test_full_verification.py
```

The integration workflow performs the following operations:

1. Extracts user requirements using an LLM.
2. Converts requirements into structured propositions.
3. Loads a generated travel itinerary.
4. Extracts and maps itinerary activities.
5. Verifies user constraints.
6. Checks real-world opening hours.
7. Generates a consolidated verification report.

Note: Update the itinerary file path in the integration script to match your local project directory before execution.

### 4. Run Tests

```bash
pytest
```

## Sample Use Case

**User Requirement:**

Plan a one-day trip to Mysuru. Visit Mysore Palace at 9 AM and spend at least three hours there. After that, visit Mysore Zoo.

The system processes the request through the following stages:

1. **Requirement Extraction:** Identifies activity ordering, time restrictions, and minimum duration requirements.
2. **Proposition Validation:** Validates the extracted propositions using Pydantic.
3. **Activity Mapping:** Matches extracted requirements with activities in the generated itinerary.
4. **Constraint Verification:** Uses Z3-based constraint checks to determine whether the itinerary satisfies the requirements.
5. **Real-World Verification:** Retrieves place information and checks opening hours using Geoapify.
6. **Report Generation:** Produces structured reports showing satisfied, violated, and unknown conditions.

## Output Reports

The project generates JSON-based verification reports, including:

- `verification_report.json`
- `verification_report_mysore.json`
- `opening_hours_report.json`

These reports summarize itinerary constraint verification and real-world opening-hours checks.

## Future Enhancements

- Integrate semantic matching for more robust activity-to-proposition mapping.
- Extend real-world verification to traffic and weather conditions.
- Support additional transportation modes.
- Improve constraint handling for complex multi-day itineraries.
- Develop a user-friendly interface for submitting requirements and viewing verification results.
- Extend verification to handle uncertainty in real-world data.

## Conclusion

Machine Reasoning combines LLM-based natural-language understanding, formal constraint solving, and real-world fact acquisition to verify AI-generated travel itineraries.

By translating user requirements into structured logical propositions and validating them against itinerary schedules and real-world information, the system provides a systematic approach to improving itinerary consistency, feasibility, and reliability.