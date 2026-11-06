from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class HintRequest(BaseModel):
    problem_index: int = Field(..., ge=0, description="0-indexed position of the practice problem in this step")
    attempt_text: str = Field(
        ...,
        min_length=30,
        description="The student's explanation of what they have attempted so far (minimum 30 characters)",
    )
    level: int = Field(
        ...,
        ge=1,
        le=4,
        description="Requested hint level: 1 (guiding question), 2 (nudge), 3 (partial hint), 4 (approach outline)",
    )
    problem_text: str | None = Field(
        None,
        description="Optional problem statement context passed directly by the client",
    )


class HintResult(BaseModel):
    """Structured AI output model for generated hints."""
    hint: str = Field(..., description="The hint text adhering strictly to the requested level guidelines")
    level: int = Field(..., ge=1, le=4, description="Echoed hint level")


class HintResponse(BaseModel):
    id: int
    plan_step_id: int
    problem_index: int
    hint_level_used: int
    hint_text: str
    hints_used_today: int
    remaining_today: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PracticeAttemptResponse(BaseModel):
    id: int
    plan_step_id: int
    problem_index: int
    attempt_text: str
    hint_level_used: int
    hint_text: str | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
