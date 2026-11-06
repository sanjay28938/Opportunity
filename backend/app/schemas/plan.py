from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

# --- Types & Enums ---
StepType = Literal["learn", "practice", "project"]
FitLevel = Literal["low", "medium", "high"]
PriorityLevel = Literal["high", "medium", "low"]


# --- 1. Roles Analysis Schemas ---
class RoleFit(BaseModel):
    role_name: str = Field(
        ...,
        description="Target role name or domain",
    )
    fit_level: FitLevel = Field(
        ...,
        description="Qualitative fit based on current skills and background (low, medium, high - no fake percentages)",
    )
    reasons: list[str] = Field(
        ...,
        min_length=1,
        description="Clear, honest justification for this fit level based on the student's profile",
    )
    strengths: list[str] = Field(
        ...,
        description="Student's existing skills or aptitudes that translate well to this role",
    )


class RolesAnalysis(BaseModel):
    roles: list[RoleFit] = Field(
        ...,
        min_length=1,
        description="Analysis of target domains",
    )


# --- 2. Skill Gaps Schemas ---
class SkillItem(BaseModel):
    skill: str = Field(..., description="Name of the technology or concept")
    priority: PriorityLevel = Field(..., description="Learning priority: high, medium, or low")
    reason: str = Field(..., description="Short explanation of why this skill is needed for the target role")


class SkillGapsAnalysis(BaseModel):
    existing_strengths: list[SkillItem] = Field(
        default_factory=list,
        description="Skills the student already knows that directly transfer to the target role",
    )
    missing_skills: list[SkillItem] = Field(
        ...,
        description="Critical skills the student currently lacks that are required for the target role",
    )
    partial_skills: list[SkillItem] = Field(
        default_factory=list,
        description="Skills where the student has elementary familiarity but needs deeper production mastery",
    )


# --- 3. Roadmap Schemas ---
class RoadmapStep(BaseModel):
    title: str = Field(..., description="Action-oriented title for the step")
    description: str = Field(
        ...,
        description="Concise, 1-2 sentence technical guidance and specific concepts (no URLs or courses)",
    )
    estimated_hours: int = Field(..., ge=1, description="Estimated hours required to complete this step")
    type: StepType = Field(..., description="Step category: learn, practice, or project")
    key_topics: list[str] = Field(
        default_factory=list,
        description="Core syllabus topics, APIs, and concepts to prepare and master",
    )
    practice_tasks: list[str] = Field(
        default_factory=list,
        description="Concrete practice challenges or coding problems to solve",
    )
    verification_check: str | None = Field(
        default=None,
        description="Concrete self-check question or verification criterion",
    )
    theory_question: str | None = Field(
        default=None,
        description="Conceptual scenario or question testing comprehension of that day's theory",
    )
    theory_answer: str | None = Field(
        default=None,
        description="Self-check verification answer for the theory question",
    )
    coding_problem: str | None = Field(
        default=None,
        description="Concrete programming problem solving task using that day's concept",
    )


class CheckpointScheduleItem(BaseModel):
    checkpoint_index: int = Field(..., description="Checkpoint ordinal number (1, 2, ...)")
    day_number: int = Field(..., description="Target program day (20, 40, 60, ...)")
    scheduled_date: str = Field(..., description="Estimated or scheduled calendar date (YYYY-MM-DD)")
    phase_name: str = Field(..., description="Phase title evaluated at this checkpoint")
    target_concepts: list[str] = Field(default_factory=list, description="Core concepts assessed")


class RoadmapPhase(BaseModel):
    name: str = Field(..., description="Phase title (e.g., Foundations, API Design, Capstone)")
    goal: str = Field(..., description="Concrete, verifiable milestone achieved at phase completion")
    weeks: list[int] = Field(..., min_length=1, description="Week numbers covered by this phase")
    checkpoint_index: int | None = Field(default=None, description="Upcoming 20-day checkpoint index")
    steps: list[RoadmapStep] = Field(..., min_length=1, description="Steps within this phase")


class Roadmap(BaseModel):
    summary: str = Field(..., description="Personalized assessment and timeline pacing overview")
    total_weeks: int = Field(..., ge=1, description="Total duration of the roadmap in weeks")
    phases: list[RoadmapPhase] = Field(..., min_length=1, description="Sequential phases of the roadmap")


# --- 4. Project Suggestions Schemas ---
class ProjectIdea(BaseModel):
    title: str = Field(..., description="Distinctive project name avoiding generic clones")
    problem_statement: str = Field(..., description="Real problem the application solves")
    real_world_use_case: str = Field(..., description="Practical industry or consumer context")
    required_skills: list[str] = Field(..., min_length=1, description="Skills exercised by building this")
    suggested_stack: list[str] = Field(..., min_length=1, description="Concrete technologies and libraries")
    key_features: list[str] = Field(..., min_length=2, description="Essential features to implement")
    milestones: list[str] = Field(..., min_length=2, description="Ordered implementation checkpoints")
    why_resume_worthy: str = Field(..., description="Why this demonstrates production readiness to recruiters")


class ProjectSuggestions(BaseModel):
    projects: list[ProjectIdea] = Field(
        ...,
        min_length=3,
        max_length=3,
        description="Exactly 3 tailored, non-trivial, resume-worthy project concepts",
    )


# --- 5. Composite Plan Result Schema ---
class PlanResult(BaseModel):
    roles_analysis: RolesAnalysis
    skill_gaps: SkillGapsAnalysis
    roadmap: Roadmap
    projects: ProjectSuggestions
    duration_months: int = Field(default=3, description="Program track duration in months (3 or 6)")
    roadmap_pattern: str = Field(default="pattern_2", description="Roadmap track pattern (pattern_1 for score >= 50, pattern_2 for score < 50)")
    starting_level: str = Field(default="beginner", description="Diagnostic starting benchmark level")
    checkpoint_schedule: list[CheckpointScheduleItem] = Field(
        default_factory=list,
        description="20-day scheduled checkpoint milestones",
    )


# --- 6. Database / API Response Schemas ---
class PlanStepResponse(BaseModel):
    id: int
    plan_id: int
    phase_name: str
    checkpoint_index: int | None = None
    title: str
    description: str
    estimated_hours: int
    step_type: str
    order_index: int
    is_done: bool
    completed_at: datetime | None
    key_topics: list[str] = Field(default_factory=list)
    practice_tasks: list[str] = Field(default_factory=list)
    verification_check: str | None = None
    theory_question: str | None = None
    theory_answer: str | None = None
    coding_problem: str | None = None

    model_config = ConfigDict(from_attributes=True)


class PlanResponse(BaseModel):
    id: int
    user_id: int
    target_role: str
    duration_months: int = 5
    roadmap_pattern: str = "pattern_2"
    starting_level: str = "beginner"
    checkpoint_schedule: list[CheckpointScheduleItem] = Field(default_factory=list)
    next_checkpoint: CheckpointScheduleItem | None = None
    result_json: PlanResult
    prompt_version: str
    source: str = "ai"
    created_at: datetime
    steps: list[PlanStepResponse]

    model_config = ConfigDict(from_attributes=True)


class PlanSummaryResponse(BaseModel):
    id: int
    user_id: int
    target_role: str
    duration_months: int = 5
    roadmap_pattern: str = "pattern_2"
    starting_level: str = "beginner"
    next_checkpoint: CheckpointScheduleItem | None = None
    prompt_version: str
    source: str = "ai"
    created_at: datetime
    total_steps: int
    completed_steps: int

    model_config = ConfigDict(from_attributes=True)
