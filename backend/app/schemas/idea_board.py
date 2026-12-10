from datetime import datetime
import re
from typing import Any, Literal
from pydantic import BaseModel, Field, field_validator

from app.schemas.safe_url import validate_safe_http_url


# Contact detection regexes
EMAIL_REGEX = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", re.IGNORECASE)
PHONE_REGEX = re.compile(
    r"(?:(?:\+|00)\d{1,3}[-.\s]?)?(?:\(?\d{2,4}\)?[-.\s]?)?\d{3,4}[-.\s]?\d{3,4}\b|\b\d{10,12}\b"
)


def validate_no_contact_info(value: str | None, field_label: str = "This field") -> str | None:
    if not value:
        return value
    if EMAIL_REGEX.search(value):
        raise ValueError(
            f"Personal contact details (email addresses) are not permitted in {field_label} to protect student privacy."
        )
    # Check for phone numbers
    # Filter out small integers like years 2026 or small numbers
    for match in PHONE_REGEX.finditer(value):
        candidate = match.group(0).strip()
        digits_only = re.sub(r"\D", "", candidate)
        if len(digits_only) >= 10:
            raise ValueError(
                f"Personal contact details (phone numbers) are not permitted in {field_label} to protect student privacy."
            )
    return value


class HelpNeededSchema(BaseModel):
    skills: list[str] = Field(default_factory=list, description="Skills required for the project")
    roles: list[str] = Field(default_factory=list, description="Roles needed on the team")

    @field_validator("skills", "roles")
    @classmethod
    def validate_entries(cls, v: list[str]) -> list[str]:
        cleaned = []
        for item in v:
            val = item.strip()
            if val:
                validate_no_contact_info(val, "skills/roles")
                cleaned.append(val)
        return cleaned[:10]


class BoardIdeaCreate(BaseModel):
    title: str = Field(..., min_length=5, max_length=200)
    problem: str = Field(..., min_length=10, max_length=10000)
    help_needed: HelpNeededSchema = Field(default_factory=HelpNeededSchema)
    stage: Literal["concept", "prototyping", "mvp", "scaling"] = "concept"
    tags: list[str] = Field(default_factory=list)
    display_nickname: str = Field(..., min_length=2, max_length=50)
    reveal_name: bool = Field(default=False)
    consent_featured: bool = Field(default=False)
    accept_code_of_conduct: bool = Field(
        ...,
        description="Must be true to acknowledge compliance with collaboration and anti-harassment rules",
    )

    @field_validator("title")
    @classmethod
    def validate_title_contact(cls, v: str) -> str:
        validate_no_contact_info(v, "the idea title")
        return v.strip()

    @field_validator("problem")
    @classmethod
    def validate_problem_contact(cls, v: str) -> str:
        validate_no_contact_info(v, "the problem statement")
        return v.strip()

    @field_validator("display_nickname")
    @classmethod
    def validate_nickname_contact(cls, v: str) -> str:
        validate_no_contact_info(v, "the display nickname")
        return v.strip()

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, v: list[str]) -> list[str]:
        cleaned = []
        for tag in v:
            t = tag.strip().lower()
            if t:
                validate_no_contact_info(t, "tags")
                cleaned.append(t)
        return cleaned[:10]

    @field_validator("accept_code_of_conduct")
    @classmethod
    def validate_conduct(cls, v: bool) -> bool:
        if not v:
            raise ValueError("You must accept the student collaboration code of conduct before posting.")
        return v


class BoardIdeaUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=5, max_length=200)
    problem: str | None = Field(default=None, min_length=10, max_length=10000)
    help_needed: HelpNeededSchema | None = None
    stage: Literal["concept", "prototyping", "mvp", "scaling"] | None = None
    tags: list[str] | None = None
    display_nickname: str | None = Field(default=None, min_length=2, max_length=50)
    reveal_name: bool | None = None
    status: Literal["open", "closed", "archived"] | None = None
    consent_featured: bool | None = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str | None) -> str | None:
        return validate_no_contact_info(v, "the idea title")

    @field_validator("problem")
    @classmethod
    def validate_problem(cls, v: str | None) -> str | None:
        return validate_no_contact_info(v, "the problem statement")

    @field_validator("display_nickname")
    @classmethod
    def validate_nickname(cls, v: str | None) -> str | None:
        return validate_no_contact_info(v, "the display nickname")


class BoardReactionToggle(BaseModel):
    type: Literal["great_idea", "i_can_help", "needs_a_closer_look"]


class BoardCommentCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=5000)

    @field_validator("content")
    @classmethod
    def validate_content(cls, v: str) -> str:
        validate_no_contact_info(v, "comments")
        return v.strip()


class BoardJoinRequestCreate(BaseModel):
    skill_offered: str = Field(..., min_length=2, max_length=200)
    message: str = Field(..., min_length=5, max_length=2000)

    @field_validator("skill_offered")
    @classmethod
    def validate_skill(cls, v: str) -> str:
        validate_no_contact_info(v, "the offered skill")
        return v.strip()

    @field_validator("message")
    @classmethod
    def validate_message(cls, v: str) -> str:
        validate_no_contact_info(v, "the join request message")
        return v.strip()


class BoardJoinRequestReview(BaseModel):
    status: Literal["accepted", "declined"]


class BoardProgressUpdateCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    content: str = Field(..., min_length=5, max_length=10000)

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str) -> str:
        validate_no_contact_info(v, "the update title")
        return v.strip()

    @field_validator("content")
    @classmethod
    def validate_content(cls, v: str) -> str:
        validate_no_contact_info(v, "the update content")
        return v.strip()


class TeamSpaceLinkItem(BaseModel):
    title: str = Field(..., min_length=1, max_length=100)
    url: str = Field(..., min_length=1, max_length=500)

    @field_validator("url")
    @classmethod
    def validate_url(cls, v: str) -> str:
        validated = validate_safe_http_url(v, field_name="url", allow_empty=False)
        assert validated is not None
        return validated


class BoardTeamSpaceUpdate(BaseModel):
    notes: str = Field(..., max_length=50000)
    links: list[TeamSpaceLinkItem] = Field(default_factory=list)


class BoardReportCreate(BaseModel):
    target_type: Literal["idea", "comment", "update"]
    target_id: int
    reason: str = Field(..., min_length=3, max_length=100)
    details: str | None = Field(default=None, max_length=2000)


class BoardReportReview(BaseModel):
    status: Literal["actioned", "dismissed"]
    action_taken: str | None = Field(default=None, max_length=100)
    hide_target: bool = False
    remove_target: bool = False


# Response Models

class AuthorDisplayInfo(BaseModel):
    id: int
    display_name: str
    display_nickname: str
    real_name: str | None = None
    real_email: str | None = None
    is_name_revealed: bool
    is_author: bool


class BoardReactionSummary(BaseModel):
    great_idea_count: int = 0
    i_can_help_count: int = 0
    needs_a_closer_look_count: int = 0
    user_reactions: list[str] = Field(default_factory=list)


class BoardTeamMemberResponse(BaseModel):
    id: int
    user_id: int
    full_name: str
    role: str
    joined_at: datetime


class BoardCommentResponse(BaseModel):
    id: int
    idea_id: int
    author_id: int
    author_name: str
    content: str
    is_helpful: bool
    status: str
    created_at: datetime


class BoardJoinRequestResponse(BaseModel):
    id: int
    idea_id: int
    requester_id: int
    requester_name: str
    requester_email: str | None = None
    skill_offered: str
    message: str
    status: str
    created_at: datetime


class BoardUpdateResponse(BaseModel):
    id: int
    idea_id: int
    author_id: int
    author_name: str
    title: str
    content: str
    created_at: datetime


class BoardTeamSpaceResponse(BaseModel):
    idea_id: int
    notes: str
    links: list[dict[str, str]]
    updated_at: datetime
    updated_by_name: str | None = None


class BoardIdeaListItem(BaseModel):
    id: int
    college_id: int
    title: str
    problem: str
    help_needed: dict[str, Any]
    stage: str
    tags: list[str]
    author: AuthorDisplayInfo
    status: str
    is_featured: bool
    consent_featured: bool
    reactions_summary: BoardReactionSummary
    comment_count: int
    team_size: int
    created_at: datetime


class BoardIdeaDetailResponse(BaseModel):
    id: int
    college_id: int
    title: str
    problem: str
    help_needed: dict[str, Any]
    stage: str
    tags: list[str]
    author: AuthorDisplayInfo
    status: str
    is_featured: bool
    consent_featured: bool
    reactions_summary: BoardReactionSummary
    comment_count: int
    team_size: int
    created_at: datetime
    updated_at: datetime
    comments: list[BoardCommentResponse]
    team_members: list[BoardTeamMemberResponse]
    updates: list[BoardUpdateResponse]
    user_team_role: str | None = None  # "owner", "member", or None
    user_join_request_status: str | None = None  # "pending", "accepted", "declined", or None
    join_requests: list[BoardJoinRequestResponse] = Field(default_factory=list)
    team_space: BoardTeamSpaceResponse | None = None


class CollegeIdeasStatsResponse(BaseModel):
    total_ideas: int
    teams_formed: int
    active_teams: int
    pending_reports_count: int


class ReportResponse(BaseModel):
    id: int
    reporter_id: int
    reporter_name: str
    college_id: int
    target_type: str
    target_id: int
    target_snippet: str | None = None
    reason: str
    details: str | None = None
    status: str
    action_taken: str | None = None
    created_at: datetime
    reviewed_at: datetime | None = None
