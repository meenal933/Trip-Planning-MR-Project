from typing import Literal, Union, Annotated
from pydantic import BaseModel, Field, ConfigDict, model_validator


# Common properties shared by all propositions
class BaseProposition(BaseModel):

    model_config = ConfigDict(extra="forbid")

    id: str
    source_requirement: str


# 1. Ordering constraint
class OrderingProposition(BaseProposition):

    type: Literal["ordering"] = "ordering"

    subject: str
    object: str

    relation: Literal["before", "after"]


# 2. Time window constraint
class TimeWindowProposition(BaseProposition):

    type: Literal["time_window"] = "time_window"

    activity: str

    start_after: str | None = None
    start_before: str | None = None

    end_after: str | None = None
    end_before: str | None = None

    @model_validator(mode="after")
    def check_time_conditions(self):

        if not any([
            self.start_after,
            self.start_before,
            self.end_after,
            self.end_before
        ]):
            raise ValueError(
                "At least one time condition must be specified"
            )

        return self


# 3. No overlap constraint
class NoOverlapProposition(BaseProposition):

    type: Literal["no_overlap"] = "no_overlap"

    activities: list[str] | None = None

    scope: Literal["specified", "all_activities"]


# 4. Travel duration constraint
class TravelDurationProposition(BaseProposition):

    type: Literal["travel_duration"] = "travel_duration"

    from_activity: str
    to_activity: str

    min_duration: int
    unit: Literal["minutes"] = "minutes"


# 5. Activity duration constraint
class ActivityDurationProposition(BaseProposition):

    type: Literal["activity_duration"] = "activity_duration"

    activity: str

    min_duration: int | None = None
    max_duration: int | None = None

    unit: Literal["minutes"] = "minutes"

    @model_validator(mode="after")
    def check_duration(self):

        if self.min_duration is None and self.max_duration is None:
            raise ValueError(
                "At least one duration limit must be specified"
            )

        if (
            self.min_duration is not None
            and self.max_duration is not None
            and self.min_duration > self.max_duration
        ):
            raise ValueError(
                "Minimum duration cannot exceed maximum duration"
            )

        return self

# 6. Must-visit constraint
class MustVisitProposition(BaseProposition):

    type: Literal["must_visit"] = "must_visit"

    activity: str


# Combine all proposition types
Proposition = Annotated[
    Union[
        OrderingProposition,
        TimeWindowProposition,
        NoOverlapProposition,
        TravelDurationProposition,
        MustVisitProposition,
        ActivityDurationProposition
    ],
    Field(discriminator="type")
]


# Complete proposition collection
class ExtractionWarning(BaseModel):

    source_requirement: str
    reason: str


class ExtractionResult(BaseModel):

    propositions: list[Proposition]

    warnings: list[ExtractionWarning] = Field(
        default_factory=list
    )

    unsupported_requirements: list[ExtractionWarning] = Field(
        default_factory=list
    )

    @model_validator(mode="after")
    def check_unique_ids(self):

        ids = [p.id for p in self.propositions]

        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate proposition IDs found")

        return self