from datetime import datetime
from typing import Any
from pydantic import BaseModel, ConfigDict, Field


class CohortGroupingItem(BaseModel):
    domain_id: int
    domain_name: str
    duration_months: int
    student_count: int
    is_eligible: bool
    min_cohort_size: int = 5
    level_distribution: dict[str, int]
    active_request_id: int | None = None
    active_request_status: str | None = None


class CohortGroupingsResponse(BaseModel):
    items: list[CohortGroupingItem]
    min_cohort_size: int
    total_students: int


class CohortRequestCreate(BaseModel):
    domain_id: int
    duration_months: int = Field(..., ge=3, le=6)
    proposed_start_date: datetime
    note: str | None = Field(None, max_length=1000)


class CohortCheckpointItem(BaseModel):
    id: int
    cohort_request_id: int
    checkpoint_index: int
    day_number: int
    scheduled_date: datetime
    status: str
    mode: str
    supervised_session_code: str | None = None
    reschedule_reason: str | None = None
    approval_status: str = "not_requested"
    requested_at: datetime | None = None
    request_note: str | None = None
    head_admin_approval_note: str | None = None
    approved_at: datetime | None = None
    window_duration_hours: int = 4
    opened_at: datetime | None = None
    closed_at: datetime | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CohortRequestItem(BaseModel):
    id: int
    college_id: int
    college_name: str | None = None
    domain_id: int
    domain_name: str | None = None
    duration_months: int
    student_count: int
    starting_level_distribution: dict[str, Any]
    proposed_start_date: datetime
    approved_start_date: datetime | None = None
    note: str | None = None
    status: str
    head_admin_note: str | None = None
    checkpoints: list[CohortCheckpointItem] = []
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CohortRequestApprove(BaseModel):
    approved_start_date: datetime | None = None
    note: str | None = Field(None, max_length=1000)


class CohortRequestReject(BaseModel):
    reason_note: str = Field(..., min_length=3, max_length=1000)


class CohortCheckpointReschedule(BaseModel):
    new_scheduled_date: datetime
    reason: str = Field(..., min_length=3, max_length=500)


class CohortCheckpointModeUpdate(BaseModel):
    mode: str = Field(..., pattern="^(open_window|supervised)$")


class SupervisedSessionCodeVerify(BaseModel):
    checkpoint_index: int
    session_code: str = Field(..., min_length=4, max_length=30)


class CheckpointApprovalRequestPayload(BaseModel):
    request_note: str | None = Field(None, max_length=1000)


class CheckpointApprovePayload(BaseModel):
    approval_note: str | None = Field(None, max_length=1000)


class CheckpointRejectPayload(BaseModel):
    rejection_note: str = Field(..., min_length=3, max_length=1000)


class CheckpointSchedulePayload(BaseModel):
    scheduled_date: datetime
    mode: str = Field("open_window", pattern="^(open_window|supervised)$")
    window_duration_hours: int = Field(4, ge=1, le=72)

