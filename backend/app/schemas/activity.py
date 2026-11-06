from datetime import date, datetime
from pydantic import BaseModel, Field


class TaskSubmissionPayload(BaseModel):
    submission_content: str = Field(..., min_length=5, description="Student's solution, code snippet, or conceptual reflection")
    activity_type: str = Field(default="coding_problem", description="'theory_drill' or 'coding_problem'")


class TaskSubmissionResponse(BaseModel):
    id: int
    plan_step_id: int
    activity_type: str
    submission_content: str
    activity_date: date
    created_at: datetime
    step_is_done: bool
    current_streak: int


class ActivityDayItem(BaseModel):
    date: str
    count: int


class StreakResponse(BaseModel):
    current_streak: int
    longest_streak: int
    total_activities: int
    last_active_date: str | None = None
    activity_calendar: list[ActivityDayItem]
