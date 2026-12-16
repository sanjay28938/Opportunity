"""Head Admin Syllabus Management API.
Allows Head Admins to inspect all domain syllabi and interactively update weeks, days, concepts, and tasks.
"""

import logging
import uuid
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import select, func

from app.api.deps import get_db, require_head_admin
from app.models.user import User
from app.models.domain import Domain, Skill
from app.models.profile import Profile
from app.models.curriculum import CurriculumWeek, CurriculumDay, Concept, DayTask, QuickCheckQuestion
from app.models.audit_log import AuditLog
from app.services import domain_builder_service, batch_synthesis_service, review_publish_service
from app.services.error_utils import safe_validation_detail

logger = logging.getLogger("opportunity.api.admin_syllabus")

router = APIRouter(prefix="/admin/syllabus", tags=["admin_syllabus"])


# ----------------------------------------------------------------------
# Request & Response Schemas
# ----------------------------------------------------------------------

class DomainProgressResponse(BaseModel):
    domain_id: int
    domain_name: str
    total_concepts: int
    needs_content: int
    drafted: int
    reviewed: int
    published: int
    pct_published: float
    pct_ready: float


class DomainSyllabusSummary(BaseModel):
    id: int
    name: str
    description: str
    total_weeks: int
    total_days: int
    total_concepts: int
    total_tasks: int
    total_questions: int
    enrolled_students: int
    version_tag: str | None = None
    progress: DomainProgressResponse | None = None


class ConceptApproveRequest(BaseModel):
    note: str | None = None


class ConceptRejectRequest(BaseModel):
    note: str = Field(..., min_length=1)


class ConceptInlineUpdateRequest(BaseModel):
    title: str | None = None
    estimated_minutes: int | None = None
    tier: str | None = None
    visual_needed: bool | None = None
    content_blocks: list[dict[str, Any]] | None = None
    drills: list[dict[str, Any]] | None = None
    quick_checks: list[dict[str, Any]] | None = None


class DomainPublishRequest(BaseModel):
    version_tag: str | None = None


class BlueprintPreviewRequest(BaseModel):
    # SECURITY REMEDIATION (M-SEC-14): server-side size cap mirroring the
    # client 2 MB pre-read guard; oversized payloads 422 before parsing.
    csv_text: str = Field(..., min_length=1, max_length=2 * 1024 * 1024)


class BlueprintImportRequest(BaseModel):
    rows: list[dict[str, Any]] | None = None
    csv_text: str | None = Field(default=None, max_length=2 * 1024 * 1024)


class DomainCloneRequest(BaseModel):
    new_name: str = Field(..., min_length=2, max_length=100)
    new_description: str | None = Field(default=None)
    skills: list[str] | None = None


class LinkSharedConceptRequest(BaseModel):
    source_concept_id: str = Field(..., min_length=1)


class BatchEstimateRequest(BaseModel):
    scope: str = Field(default="domain", pattern="^(domain|week|concept)$")
    week_id: int | None = None
    concept_ids: list[str] | None = None


class BatchStartRequest(BaseModel):
    scope: str = Field(default="domain", pattern="^(domain|week|concept)$")
    week_id: int | None = None
    concept_ids: list[str] | None = None
    confirmed_multi_week: bool = False



class DomainCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    description: str = Field(..., min_length=5)
    skills: list[str] | None = None


class DomainUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = Field(default=None, min_length=5)


class WeekCreateRequest(BaseModel):
    week_number: int | None = None
    title: str = Field(..., min_length=2, max_length=200)
    goal: str = Field(..., min_length=5)
    status: str = Field(default="published")


class WeekStatusRequest(BaseModel):
    status: str = Field(..., pattern="^(draft|published|archived)$")


class WeekUpdateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    goal: str = Field(..., min_length=5)


class DayCreateRequest(BaseModel):
    day_number: int | None = None
    title: str = Field(..., min_length=2, max_length=200)
    goal: str = Field(..., min_length=5)
    estimated_minutes: int = Field(default=150, ge=10, le=480)


class DayUpdateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    goal: str = Field(..., min_length=5)
    estimated_minutes: int | None = Field(default=150, ge=10, le=480)


class ConceptCreateRequest(BaseModel):
    id: str | None = None
    title: str = Field(..., min_length=2, max_length=200)
    estimated_minutes: int = Field(default=10, ge=5, le=120)
    difficulty: str = Field(default="basic")
    is_core: bool = True
    tier: str | None = Field(default="standard")
    visual_needed: bool | None = Field(default=False)
    content_blocks: list[dict[str, Any]] | None = None


class ConceptUpdateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    estimated_minutes: int | None = Field(default=30, ge=5, le=120)
    difficulty: str | None = Field(default="basic")
    is_core: bool | None = Field(default=True)
    content_blocks: list[dict[str, Any]] | None = None


class TaskCreateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    statement: str = Field(..., min_length=5)
    task_type: str = Field(default="write_code")
    starter_code: str | None = None
    expected_output: str | None = None
    verification_criteria: str | None = None
    reference_solution: str | None = None


class TaskUpdateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    statement: str = Field(..., min_length=5)
    task_type: str | None = None
    starter_code: str | None = None
    expected_output: str | None = None
    verification_criteria: str | None = None


def generate_default_concept_blocks(title: str) -> list[dict[str, Any]]:
    """Synthesizes an authentic 10-part textbook master chapter for newly created concepts."""
    return [
        {
            "type": "theory_deep_dive",
            "title": f"Executive Overview & Mechanics: {title}",
            "paragraphs": [
                f"{title} represents an essential architectural foundation in enterprise-grade software and data systems.",
                f"Mastering {title} enables software engineers and analysts to design reliable, scalable, and deterministic workflows.",
            ],
            "analogy": f"Think of {title} like a precision assembly line where every state transition is deterministic and strictly verified.",
            "mechanics": [
                f"Phase 1: Initializing {title} state and parsing input parameters.",
                f"Phase 2: Executing core logic with zero runtime side-effects.",
                f"Phase 3: Persisting results and releasing allocated resources.",
            ],
            "problem_solved": f"Eliminates fragility, state inconsistencies, and race conditions in production environments.",
            "formal_foundations": [
                f"Invariant 1: State consistency across all invocations of {title}.",
                "Invariant 2: Deterministic error propagation and resource cleanup.",
            ],
            "case_study": {
                "title": f"Enterprise Outage Postmortem: {title} Failure",
                "incident": f"A high-traffic service experienced degraded performance due to misconfigured {title}.",
                "root_cause": "Improper state handling and lack of defensive guardrails under peak load.",
                "remediation": f"Refactored to apply standard {title} patterns with circuit breakers and timeouts.",
            },
            "code_anatomy": [
                {"line": "// Step 1", "purpose": "Declare explicit types and interfaces."},
                {"line": "// Step 2", "purpose": f"Execute {title} with bounds validation."},
                {"line": "// Step 3", "purpose": "Handle errors defensively and close connections."},
            ],
            "failure_modes": [
                {"bad": "Assuming inputs are always valid", "good": "Enforce strict schema validation at the boundary"},
                {"bad": "Ignoring connection timeouts", "good": "Always configure exponential backoff and deadlines"},
            ],
            "tradeoffs_matrix": [
                {"approach": "Synchronous Direct", "throughput": "High", "latency": "Low", "complexity": "Minimal"},
                {"approach": "Asynchronous Buffered", "throughput": "Maximum", "latency": "Medium", "complexity": "Moderate"},
            ],
            "interview_qa": [
                {
                    "question": f"How does {title} scale in distributed enterprise deployments?",
                    "answer": f"By partitioning state, leveraging idempotent operations, and maintaining strict invariants.",
                }
            ],
            "rule_of_thumb": f"Always structure {title} to fail closed and cleanly report state to observability telemetry.",
        },
        {
            "type": "example",
            "title": f"Production Implementation: {title}",
            "code": f"// Enterprise implementation of {title}\nfunction execute() {{\n  // Production pattern\n  return true;\n}}",
            "output": "true",
        },
        {
            "type": "program",
            "title": f"Hands-On Drill: {title}",
            "code": f"// Complete the {title} logic\nfunction solution() {{\n  return 'verified';\n}}",
            "expected_output": "verified",
        },
        {
            "type": "takeaway",
            "content": f"Mastery of {title} ensures dependable software and data pipelines across distributed enterprise architectures.",
        },
    ]


# ----------------------------------------------------------------------
# Endpoints
# ----------------------------------------------------------------------

@router.get(
    "/domains",
    response_model=list[DomainSyllabusSummary],
    status_code=status.HTTP_200_OK,
    summary="List all domains with syllabus statistics and student enrollments",
)
def list_domains_syllabus_summary(
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> list[DomainSyllabusSummary]:
    domains = db.execute(select(Domain).order_by(Domain.id)).scalars().all()
    summaries = []

    for d in domains:
        total_weeks = db.scalar(
            select(func.count(CurriculumWeek.id)).where(CurriculumWeek.domain_id == d.id)
        ) or 0

        total_days = db.scalar(
            select(func.count(CurriculumDay.id))
            .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
            .where(CurriculumWeek.domain_id == d.id)
        ) or 0

        total_concepts = db.scalar(
            select(func.count(Concept.id))
            .join(CurriculumDay, Concept.day_id == CurriculumDay.id)
            .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
            .where(CurriculumWeek.domain_id == d.id)
        ) or 0

        total_tasks = db.scalar(
            select(func.count(DayTask.id))
            .join(CurriculumDay, DayTask.day_id == CurriculumDay.id)
            .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
            .where(CurriculumWeek.domain_id == d.id)
        ) or 0

        total_questions = db.scalar(
            select(func.count(QuickCheckQuestion.id))
            .join(Concept, QuickCheckQuestion.concept_id == Concept.id)
            .join(CurriculumDay, Concept.day_id == CurriculumDay.id)
            .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
            .where(CurriculumWeek.domain_id == d.id)
        ) or 0

        enrolled_students = db.scalar(
            select(func.count(Profile.id)).where(Profile.domain_id == d.id)
        ) or 0

        prog = domain_builder_service.get_domain_progress(db, d.id)
        summaries.append(
            DomainSyllabusSummary(
                id=d.id,
                name=d.name,
                description=d.description or "",
                total_weeks=total_weeks,
                total_days=total_days,
                total_concepts=total_concepts,
                total_tasks=total_tasks,
                total_questions=total_questions,
                enrolled_students=enrolled_students,
                version_tag=d.version_tag,
                progress=DomainProgressResponse(**prog),
            )
        )

    return summaries


@router.post(
    "/domains",
    response_model=DomainSyllabusSummary,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new learning domain with optional initial skills",
)
def create_domain(
    payload: DomainCreateRequest,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> DomainSyllabusSummary:
    existing = db.execute(
        select(Domain).where(func.lower(Domain.name) == payload.name.lower().strip())
    ).scalar_one_or_none()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Domain with name '{payload.name.strip()}' already exists.",
        )

    new_domain = Domain(
        name=payload.name.strip(),
        description=payload.description.strip(),
    )
    db.add(new_domain)
    db.flush()

    if payload.skills:
        for skill_name in payload.skills:
            s_clean = skill_name.strip()
            if s_clean:
                db.add(Skill(name=s_clean, domain_id=new_domain.id, is_core=True))

    audit = AuditLog(
        actor_user_id=current_user.id,
        actor_email=current_user.email,
        actor_role=current_user.role,
        action="create_domain",
        details_json={
            "domain_id": new_domain.id,
            "name": new_domain.name,
            "skills": payload.skills or [],
        },
    )
    db.add(audit)
    db.commit()
    db.refresh(new_domain)

    logger.info(f"Head Admin user_id={current_user.id} created Domain {new_domain.id} ('{new_domain.name}')")
    return DomainSyllabusSummary(
        id=new_domain.id,
        name=new_domain.name,
        description=new_domain.description or "",
        total_weeks=0,
        total_days=0,
        total_concepts=0,
        total_tasks=0,
        total_questions=0,
        enrolled_students=0,
    )


@router.put(
    "/domains/{domain_id}",
    response_model=DomainSyllabusSummary,
    status_code=status.HTTP_200_OK,
    summary="Update domain name and description",
)
def update_domain(
    domain_id: int,
    payload: DomainUpdateRequest,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> DomainSyllabusSummary:
    domain = db.get(Domain, domain_id)
    if not domain:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Domain {domain_id} not found.")

    old_name = domain.name
    if payload.name and payload.name.strip() != domain.name:
        existing = db.execute(
            select(Domain).where(
                func.lower(Domain.name) == payload.name.lower().strip(),
                Domain.id != domain_id,
            )
        ).scalar_one_or_none()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Domain with name '{payload.name.strip()}' already exists.",
            )
        domain.name = payload.name.strip()

    if payload.description is not None:
        domain.description = payload.description.strip()

    audit = AuditLog(
        actor_user_id=current_user.id,
        actor_email=current_user.email,
        actor_role=current_user.role,
        action="update_domain",
        details_json={
            "domain_id": domain_id,
            "old_name": old_name,
            "new_name": domain.name,
        },
    )
    db.add(audit)
    db.commit()
    db.refresh(domain)

    total_weeks = db.scalar(select(func.count(CurriculumWeek.id)).where(CurriculumWeek.domain_id == domain.id)) or 0
    total_days = db.scalar(
        select(func.count(CurriculumDay.id))
        .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
        .where(CurriculumWeek.domain_id == domain.id)
    ) or 0
    total_concepts = db.scalar(
        select(func.count(Concept.id))
        .join(CurriculumDay, Concept.day_id == CurriculumDay.id)
        .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
        .where(CurriculumWeek.domain_id == domain.id)
    ) or 0
    total_tasks = db.scalar(
        select(func.count(DayTask.id))
        .join(CurriculumDay, DayTask.day_id == CurriculumDay.id)
        .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
        .where(CurriculumWeek.domain_id == domain.id)
    ) or 0
    total_questions = db.scalar(
        select(func.count(QuickCheckQuestion.id))
        .join(Concept, QuickCheckQuestion.concept_id == Concept.id)
        .join(CurriculumDay, Concept.day_id == CurriculumDay.id)
        .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
        .where(CurriculumWeek.domain_id == domain.id)
    ) or 0
    enrolled_students = db.scalar(select(func.count(Profile.id)).where(Profile.domain_id == domain.id)) or 0

    return DomainSyllabusSummary(
        id=domain.id,
        name=domain.name,
        description=domain.description or "",
        total_weeks=total_weeks,
        total_days=total_days,
        total_concepts=total_concepts,
        total_tasks=total_tasks,
        total_questions=total_questions,
        enrolled_students=enrolled_students,
    )


@router.delete(
    "/domains/{domain_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete a domain and safely clean up or cascade its syllabus",
)
def delete_domain(
    domain_id: int,
    force: bool = Query(default=False),
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    domain = db.get(Domain, domain_id)
    if not domain:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Domain {domain_id} not found.")

    enrolled_students = db.scalar(select(func.count(Profile.id)).where(Profile.domain_id == domain_id)) or 0
    if enrolled_students > 0 and not force:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Domain '{domain.name}' has {enrolled_students} enrolled student(s). Pass force=true to confirm deletion.",
        )

    domain_name = domain.name

    # Safely detach profiles by clearing domain_id
    profiles = db.execute(select(Profile).where(Profile.domain_id == domain_id)).scalars().all()
    for p in profiles:
        p.domain_id = None

    # Delete all weeks for this domain (which cascades to days, concepts, tasks, questions)
    weeks = db.execute(select(CurriculumWeek).where(CurriculumWeek.domain_id == domain_id)).scalars().all()
    for w in weeks:
        db.delete(w)

    db.delete(domain)

    audit = AuditLog(
        actor_user_id=current_user.id,
        actor_email=current_user.email,
        actor_role=current_user.role,
        action="delete_domain",
        details_json={
            "domain_id": domain_id,
            "name": domain_name,
            "enrolled_students": enrolled_students,
            "force": force,
        },
    )
    db.add(audit)
    db.commit()

    logger.info(f"Head Admin user_id={current_user.id} deleted Domain {domain_id} ('{domain_name}') [force={force}]")
    return {"ok": True, "message": f"Domain '{domain_name}' and all associated syllabus assets successfully removed."}


@router.post(
    "/domains/{domain_id}/weeks",
    status_code=status.HTTP_201_CREATED,
    summary="Create a new curriculum week in target domain roadmap",
)
def create_curriculum_week(
    domain_id: int,
    payload: WeekCreateRequest,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    domain = db.get(Domain, domain_id)
    if not domain:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Domain {domain_id} not found.")

    week_num = payload.week_number
    if not week_num or week_num < 1:
        max_num = db.scalar(
            select(func.max(CurriculumWeek.week_number)).where(CurriculumWeek.domain_id == domain_id)
        ) or 0
        week_num = max_num + 1

    existing = db.execute(
        select(CurriculumWeek).where(
            CurriculumWeek.domain_id == domain_id,
            CurriculumWeek.week_number == week_num,
            CurriculumWeek.version == 1,
        )
    ).scalar_one_or_none()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Week {week_num} already exists in Domain {domain_id}.",
        )

    new_week = CurriculumWeek(
        domain_id=domain_id,
        week_number=week_num,
        title=payload.title.strip(),
        goal=payload.goal.strip(),
        status=payload.status,
        version=1,
    )
    db.add(new_week)
    db.flush()

    audit = AuditLog(
        actor_user_id=current_user.id,
        actor_email=current_user.email,
        actor_role=current_user.role,
        action="create_curriculum_week",
        details_json={
            "domain_id": domain_id,
            "week_id": new_week.id,
            "week_number": new_week.week_number,
            "title": new_week.title,
            "status": new_week.status,
        },
    )
    db.add(audit)
    db.commit()
    db.refresh(new_week)

    logger.info(f"Head Admin user_id={current_user.id} added Week {new_week.week_number} to Domain {domain_id}")
    return {
        "id": new_week.id,
        "week_number": new_week.week_number,
        "title": new_week.title,
        "goal": new_week.goal,
        "status": new_week.status,
        "days": [],
    }


@router.get(
    "/domains/{domain_id}/weeks",
    status_code=status.HTTP_200_OK,
    summary="Get full 26-week curriculum tree for target domain",
)
def get_domain_curriculum_tree(
    domain_id: int,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    domain = db.get(Domain, domain_id)
    if not domain:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Domain {domain_id} not found.")

    weeks = db.execute(
        select(CurriculumWeek)
        .where(CurriculumWeek.domain_id == domain_id)
        .order_by(CurriculumWeek.week_number)
    ).scalars().all()

    tree = []
    for w in weeks:
        days = db.execute(
            select(CurriculumDay)
            .where(CurriculumDay.week_id == w.id)
            .order_by(CurriculumDay.day_number)
        ).scalars().all()

        days_data = []
        for d in days:
            concepts = db.execute(
                select(Concept)
                .where(Concept.day_id == d.id)
                .order_by(Concept.order_index)
            ).scalars().all()

            tasks = db.execute(
                select(DayTask)
                .where(DayTask.day_id == d.id)
                .order_by(DayTask.order_index)
            ).scalars().all()

            days_data.append({
                "id": d.id,
                "day_number": d.day_number,
                "day_type": getattr(d, "day_type", "learn"),
                "title": d.title,
                "goal": d.goal,
                "estimated_minutes": d.estimated_minutes,
                "status": d.status,
                "concepts": [
                    {
                        "id": c.id,
                        "title": c.title,
                        "order_index": c.order_index,
                        "estimated_minutes": c.estimated_minutes,
                        "difficulty": c.difficulty,
                        "tier": getattr(c, "tier", "essential"),
                        "visual_needed": getattr(c, "visual_needed", True),
                        "status": c.status or "draft",
                        "shared_from_concept_id": c.shared_from_concept_id,
                        "shared_from_title": c.shared_from.title if c.shared_from else None,
                        "is_core": c.is_core,
                        "content_blocks": domain_builder_service.resolve_concept_content_blocks(db, c),
                    }
                    for c in concepts
                ],
                "tasks": [
                    {
                        "id": t.id,
                        "task_key": t.task_key,
                        "title": t.title,
                        "statement": t.statement,
                        "starter_code": t.starter_code,
                        "expected_output": t.expected_output,
                        "verification_criteria": t.verification_criteria,
                    }
                    for t in tasks
                ],
            })

        tree.append({
            "id": w.id,
            "week_number": w.week_number,
            "title": w.title,
            "goal": w.goal,
            "status": w.status,
            "days": days_data,
        })

    return tree


@router.put(
    "/weeks/{week_id}",
    status_code=status.HTTP_200_OK,
    summary="Update curriculum week plan",
)
def update_curriculum_week(
    week_id: int,
    payload: WeekUpdateRequest,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    week_obj = db.get(CurriculumWeek, week_id)
    if not week_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Week {week_id} not found.")

    old_title = week_obj.title
    week_obj.title = payload.title
    week_obj.goal = payload.goal

    audit = AuditLog(
        actor_user_id=current_user.id,
        actor_email=current_user.email,
        actor_role=current_user.role,
        action="update_curriculum_week",
        details_json={
            "week_id": week_id,
            "domain_id": week_obj.domain_id,
            "old_title": old_title,
            "new_title": payload.title,
        },
    )
    db.add(audit)
    db.commit()
    db.refresh(week_obj)

    logger.info(f"Head Admin user_id={current_user.id} updated Week {week_id}: {payload.title}")
    return {
        "id": week_obj.id,
        "week_number": week_obj.week_number,
        "title": week_obj.title,
        "goal": week_obj.goal,
        "status": week_obj.status,
    }


@router.put(
    "/days/{day_id}",
    status_code=status.HTTP_200_OK,
    summary="Update curriculum day plan",
)
def update_curriculum_day(
    day_id: int,
    payload: DayUpdateRequest,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    day_obj = db.get(CurriculumDay, day_id)
    if not day_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Day {day_id} not found.")

    old_title = day_obj.title
    day_obj.title = payload.title
    day_obj.goal = payload.goal
    if payload.estimated_minutes:
        day_obj.estimated_minutes = payload.estimated_minutes

    audit = AuditLog(
        actor_user_id=current_user.id,
        actor_email=current_user.email,
        actor_role=current_user.role,
        action="update_curriculum_day",
        details_json={
            "day_id": day_id,
            "week_id": day_obj.week_id,
            "old_title": old_title,
            "new_title": payload.title,
        },
    )
    db.add(audit)
    db.commit()
    db.refresh(day_obj)

    logger.info(f"Head Admin user_id={current_user.id} updated Day {day_id}: {payload.title}")
    return {
        "id": day_obj.id,
        "day_number": day_obj.day_number,
        "title": day_obj.title,
        "goal": day_obj.goal,
        "estimated_minutes": day_obj.estimated_minutes,
    }


@router.put(
    "/concepts/{concept_id}",
    status_code=status.HTTP_200_OK,
    summary="Update concept syllabus details, theory, and challenge",
)
def update_curriculum_concept(
    concept_id: str,
    payload: ConceptUpdateRequest,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    concept_obj = db.get(Concept, concept_id)
    if not concept_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Concept '{concept_id}' not found.")

    old_title = concept_obj.title
    concept_obj.title = payload.title
    if payload.estimated_minutes is not None:
        concept_obj.estimated_minutes = payload.estimated_minutes
    if payload.difficulty is not None:
        concept_obj.difficulty = payload.difficulty
    if payload.is_core is not None:
        concept_obj.is_core = payload.is_core
    if payload.content_blocks is not None:
        concept_obj.content_blocks = payload.content_blocks

    audit = AuditLog(
        actor_user_id=current_user.id,
        actor_email=current_user.email,
        actor_role=current_user.role,
        action="update_curriculum_concept",
        details_json={
            "concept_id": concept_id,
            "old_title": old_title,
            "new_title": payload.title,
        },
    )
    db.add(audit)
    db.commit()
    db.refresh(concept_obj)

    logger.info(f"Head Admin user_id={current_user.id} updated Concept {concept_id}: {payload.title}")
    return {
        "id": concept_obj.id,
        "title": concept_obj.title,
        "estimated_minutes": concept_obj.estimated_minutes,
        "difficulty": concept_obj.difficulty,
        "is_core": concept_obj.is_core,
        "content_blocks": concept_obj.content_blocks,
    }


@router.put(
    "/tasks/{task_id}",
    status_code=status.HTTP_200_OK,
    summary="Update daily practice task",
)
def update_curriculum_task(
    task_id: int,
    payload: TaskUpdateRequest,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    task_obj = db.get(DayTask, task_id)
    if not task_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Task {task_id} not found.")

    old_title = task_obj.title
    task_obj.title = payload.title
    task_obj.statement = payload.statement
    if payload.task_type is not None:
        task_obj.task_type = payload.task_type
    if payload.starter_code is not None:
        task_obj.starter_code = payload.starter_code
    if payload.expected_output is not None:
        task_obj.expected_output = payload.expected_output
    if payload.verification_criteria is not None:
        task_obj.verification_criteria = payload.verification_criteria

    audit = AuditLog(
        actor_user_id=current_user.id,
        actor_email=current_user.email,
        actor_role=current_user.role,
        action="update_curriculum_task",
        details_json={
            "task_id": task_id,
            "old_title": old_title,
            "new_title": payload.title,
            "task_type": task_obj.task_type,
        },
    )
    db.add(audit)
    db.commit()
    db.refresh(task_obj)

    logger.info(f"Head Admin user_id={current_user.id} updated Task {task_id}: {payload.title}")
    return {
        "id": task_obj.id,
        "task_key": task_obj.task_key,
        "task_type": task_obj.task_type,
        "title": task_obj.title,
        "statement": task_obj.statement,
        "starter_code": task_obj.starter_code,
        "expected_output": task_obj.expected_output,
        "verification_criteria": task_obj.verification_criteria,
    }


@router.patch(
    "/weeks/{week_id}/status",
    status_code=status.HTTP_200_OK,
    summary="Toggle or set curriculum week publication status (draft/published/archived)",
)
def toggle_week_status(
    week_id: int,
    payload: WeekStatusRequest,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    week_obj = db.get(CurriculumWeek, week_id)
    if not week_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Week {week_id} not found.")

    old_status = week_obj.status
    week_obj.status = payload.status

    audit = AuditLog(
        actor_user_id=current_user.id,
        actor_email=current_user.email,
        actor_role=current_user.role,
        action="toggle_week_status",
        details_json={
            "week_id": week_id,
            "old_status": old_status,
            "new_status": payload.status,
        },
    )
    db.add(audit)
    db.commit()
    db.refresh(week_obj)

    logger.info(f"Head Admin user_id={current_user.id} set Week {week_id} status to '{payload.status}'")
    return {
        "id": week_obj.id,
        "week_number": week_obj.week_number,
        "title": week_obj.title,
        "status": week_obj.status,
    }


@router.delete(
    "/weeks/{week_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete curriculum week and cascade removal to days, concepts, and tasks",
)
def delete_curriculum_week(
    week_id: int,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    week_obj = db.get(CurriculumWeek, week_id)
    if not week_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Week {week_id} not found.")

    domain_id = week_obj.domain_id
    week_number = week_obj.week_number
    title = week_obj.title

    db.delete(week_obj)

    audit = AuditLog(
        actor_user_id=current_user.id,
        actor_email=current_user.email,
        actor_role=current_user.role,
        action="delete_curriculum_week",
        details_json={
            "week_id": week_id,
            "domain_id": domain_id,
            "week_number": week_number,
            "title": title,
        },
    )
    db.add(audit)
    db.commit()

    logger.info(f"Head Admin user_id={current_user.id} deleted Week {week_number} (ID {week_id}) from Domain {domain_id}")
    return {"ok": True, "message": f"Week {week_number} ('{title}') successfully deleted."}


@router.post(
    "/weeks/{week_id}/days",
    status_code=status.HTTP_201_CREATED,
    summary="Create a new curriculum day in target week",
)
def create_curriculum_day(
    week_id: int,
    payload: DayCreateRequest,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    week_obj = db.get(CurriculumWeek, week_id)
    if not week_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Week {week_id} not found.")

    day_num = payload.day_number
    if not day_num or day_num < 1:
        max_num = db.scalar(
            select(func.max(CurriculumDay.day_number)).where(CurriculumDay.week_id == week_id)
        ) or 0
        day_num = max_num + 1

    if day_num > 7:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Curriculum weeks allow a maximum of 7 days (requested Day {day_num}).",
        )

    existing = db.execute(
        select(CurriculumDay).where(
            CurriculumDay.week_id == week_id,
            CurriculumDay.day_number == day_num,
        )
    ).scalar_one_or_none()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Day {day_num} already exists in Week {week_id}.",
        )

    new_day = CurriculumDay(
        week_id=week_id,
        day_number=day_num,
        title=payload.title.strip(),
        goal=payload.goal.strip(),
        estimated_minutes=payload.estimated_minutes,
        status="published",
        version=1,
    )
    db.add(new_day)
    db.flush()

    audit = AuditLog(
        actor_user_id=current_user.id,
        actor_email=current_user.email,
        actor_role=current_user.role,
        action="create_curriculum_day",
        details_json={
            "week_id": week_id,
            "day_id": new_day.id,
            "day_number": new_day.day_number,
            "title": new_day.title,
        },
    )
    db.add(audit)
    db.commit()
    db.refresh(new_day)

    logger.info(f"Head Admin user_id={current_user.id} added Day {new_day.day_number} to Week {week_id}")
    return {
        "id": new_day.id,
        "day_number": new_day.day_number,
        "title": new_day.title,
        "goal": new_day.goal,
        "estimated_minutes": new_day.estimated_minutes,
        "concepts": [],
        "tasks": [],
    }


@router.delete(
    "/days/{day_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete curriculum day and cascade removal to its concepts and tasks",
)
def delete_curriculum_day(
    day_id: int,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    day_obj = db.get(CurriculumDay, day_id)
    if not day_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Day {day_id} not found.")

    week_id = day_obj.week_id
    day_number = day_obj.day_number
    title = day_obj.title

    db.delete(day_obj)

    audit = AuditLog(
        actor_user_id=current_user.id,
        actor_email=current_user.email,
        actor_role=current_user.role,
        action="delete_curriculum_day",
        details_json={
            "day_id": day_id,
            "week_id": week_id,
            "day_number": day_number,
            "title": title,
        },
    )
    db.add(audit)
    db.commit()

    logger.info(f"Head Admin user_id={current_user.id} deleted Day {day_number} (ID {day_id})")
    return {"ok": True, "message": f"Day {day_number} ('{title}') successfully deleted."}


@router.post(
    "/days/{day_id}/concepts",
    status_code=status.HTTP_201_CREATED,
    summary="Create a new concept in target day",
)
def create_curriculum_concept(
    day_id: int,
    payload: ConceptCreateRequest,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    day_obj = db.get(CurriculumDay, day_id)
    if not day_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Day {day_id} not found.")

    cid = payload.id
    if not cid or not cid.strip():
        cid = f"c_{day_id}_{uuid.uuid4().hex[:8]}"
    else:
        cid = cid.strip()

    existing = db.get(Concept, cid)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Concept with ID '{cid}' already exists.",
        )

    max_idx = db.scalar(
        select(func.max(Concept.order_index)).where(Concept.day_id == day_id)
    ) or 0

    blocks = payload.content_blocks or generate_default_concept_blocks(payload.title.strip())

    new_concept = Concept(
        id=cid,
        day_id=day_id,
        order_index=max_idx + 1,
        title=payload.title.strip(),
        estimated_minutes=payload.estimated_minutes,
        difficulty=payload.difficulty,
        is_core=payload.is_core,
        tier=payload.tier or "standard",
        visual_needed=bool(payload.visual_needed),
        content_blocks=blocks,
        status="published",
        version=1,
    )
    db.add(new_concept)
    db.flush()

    audit = AuditLog(
        actor_user_id=current_user.id,
        actor_email=current_user.email,
        actor_role=current_user.role,
        action="create_curriculum_concept",
        details_json={
            "day_id": day_id,
            "concept_id": new_concept.id,
            "title": new_concept.title,
            "order_index": new_concept.order_index,
        },
    )
    db.add(audit)
    db.commit()
    db.refresh(new_concept)

    logger.info(f"Head Admin user_id={current_user.id} added Concept '{new_concept.id}' to Day {day_id}")
    return {
        "id": new_concept.id,
        "title": new_concept.title,
        "order_index": new_concept.order_index,
        "estimated_minutes": new_concept.estimated_minutes,
        "difficulty": new_concept.difficulty,
        "is_core": new_concept.is_core,
        "tier": new_concept.tier,
        "visual_needed": new_concept.visual_needed,
        "status": new_concept.status,
        "content_blocks": new_concept.content_blocks,
    }


@router.delete(
    "/concepts/{concept_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete a concept and cascade to quick-check questions",
)
def delete_curriculum_concept(
    concept_id: str,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    concept_obj = db.get(Concept, concept_id)
    if not concept_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Concept '{concept_id}' not found.")

    day_id = concept_obj.day_id
    title = concept_obj.title

    db.delete(concept_obj)

    audit = AuditLog(
        actor_user_id=current_user.id,
        actor_email=current_user.email,
        actor_role=current_user.role,
        action="delete_curriculum_concept",
        details_json={
            "concept_id": concept_id,
            "day_id": day_id,
            "title": title,
        },
    )
    db.add(audit)
    db.commit()

    logger.info(f"Head Admin user_id={current_user.id} deleted Concept '{concept_id}' ('{title}')")
    return {"ok": True, "message": f"Concept '{concept_id}' ('{title}') successfully deleted."}


@router.post(
    "/days/{day_id}/tasks",
    status_code=status.HTTP_201_CREATED,
    summary="Create a new daily practice drill task",
)
def create_curriculum_task(
    day_id: int,
    payload: TaskCreateRequest,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    day_obj = db.get(CurriculumDay, day_id)
    if not day_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Day {day_id} not found.")

    max_idx = db.scalar(
        select(func.max(DayTask.order_index)).where(DayTask.day_id == day_id)
    ) or 0

    task_key = f"task_{day_id}_{uuid.uuid4().hex[:6]}"
    ref_sol = payload.reference_solution or payload.starter_code or payload.statement

    new_task = DayTask(
        day_id=day_id,
        task_key=task_key,
        task_type=payload.task_type,
        title=payload.title.strip(),
        statement=payload.statement.strip(),
        starter_code=payload.starter_code or "",
        expected_output=payload.expected_output or "",
        verification_criteria=payload.verification_criteria or "Output matches expected verification criteria.",
        reference_solution=ref_sol,
        order_index=max_idx + 1,
    )
    db.add(new_task)
    db.flush()

    audit = AuditLog(
        actor_user_id=current_user.id,
        actor_email=current_user.email,
        actor_role=current_user.role,
        action="create_curriculum_task",
        details_json={
            "day_id": day_id,
            "task_id": new_task.id,
            "task_key": new_task.task_key,
            "title": new_task.title,
        },
    )
    db.add(audit)
    db.commit()
    db.refresh(new_task)

    logger.info(f"Head Admin user_id={current_user.id} added Task {new_task.id} to Day {day_id}")
    return {
        "id": new_task.id,
        "task_key": new_task.task_key,
        "task_type": new_task.task_type,
        "title": new_task.title,
        "statement": new_task.statement,
        "starter_code": new_task.starter_code,
        "expected_output": new_task.expected_output,
        "verification_criteria": new_task.verification_criteria,
    }


@router.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete a daily practice drill task",
)
def delete_curriculum_task(
    task_id: int,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    task_obj = db.get(DayTask, task_id)
    if not task_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Task {task_id} not found.")

    day_id = task_obj.day_id
    title = task_obj.title

    db.delete(task_obj)

    audit = AuditLog(
        actor_user_id=current_user.id,
        actor_email=current_user.email,
        actor_role=current_user.role,
        action="delete_curriculum_task",
        details_json={
            "task_id": task_id,
            "day_id": day_id,
            "title": title,
        },
    )
    db.add(audit)
    db.commit()

    logger.info(f"Head Admin user_id={current_user.id} deleted Task {task_id} ('{title}')")
    return {"ok": True, "message": f"Task {task_id} ('{title}') successfully deleted."}


# =====================================================================
# DOMAIN BUILDER (PHASE 1: BLUEPRINT IMPORT, CLONE & SHARED CONCEPTS)
# =====================================================================

@router.post(
    "/domains/{domain_id}/blueprint/preview",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Validate and preview curriculum blueprint CSV text for target domain",
)
def preview_curriculum_blueprint(
    domain_id: int,
    payload: BlueprintPreviewRequest,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    domain = db.get(Domain, domain_id)
    if not domain:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Domain {domain_id} not found.")
    return domain_builder_service.validate_blueprint_csv(payload.csv_text)


@router.post(
    "/domains/{domain_id}/blueprint/import",
    status_code=status.HTTP_201_CREATED,
    summary="[Head Admin] Confirm and import validated blueprint rows as draft stubs",
)
def confirm_import_blueprint(
    domain_id: int,
    payload: BlueprintImportRequest,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    domain = db.get(Domain, domain_id)
    if not domain:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Domain {domain_id} not found.")

    validated_rows = payload.rows
    if validated_rows:
        # SECURITY (PSEC-020 parity): re-validate formula-leading titles in
        # client-supplied rows server-side before import.
        offending = domain_builder_service.find_formula_leading_titles(validated_rows)
        if offending:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Row value in '{offending}' starts with a spreadsheet formula character.",
            )
    if not validated_rows and payload.csv_text:
        preview = domain_builder_service.validate_blueprint_csv(payload.csv_text)
        if not preview["valid"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"CSV validation failed with {preview['error_count']} error(s).",
            )
        validated_rows = preview["rows"]

    if not validated_rows:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No valid rows provided for blueprint import.",
        )

    return domain_builder_service.import_blueprint(
        db=db,
        domain_id=domain_id,
        validated_rows=validated_rows,
        actor_user=current_user,
    )


@router.post(
    "/domains/{domain_id}/clone",
    response_model=DomainSyllabusSummary,
    status_code=status.HTTP_201_CREATED,
    summary="[Head Admin] Clone a domain with complete draft weeks, days, concepts, and tasks",
)
def clone_domain_endpoint(
    domain_id: int,
    payload: DomainCloneRequest,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> DomainSyllabusSummary:
    new_domain = domain_builder_service.clone_domain(
        db=db,
        source_domain_id=domain_id,
        new_name=payload.new_name,
        new_description=payload.new_description or "",
        skills=payload.skills,
        actor_user=current_user,
    )
    progress = domain_builder_service.get_domain_progress(db, new_domain.id)
    weeks_count = db.scalar(select(func.count(CurriculumWeek.id)).where(CurriculumWeek.domain_id == new_domain.id)) or 0
    days_count = db.scalar(
        select(func.count(CurriculumDay.id))
        .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
        .where(CurriculumWeek.domain_id == new_domain.id)
    ) or 0
    tasks_count = db.scalar(
        select(func.count(DayTask.id))
        .join(CurriculumDay, DayTask.day_id == CurriculumDay.id)
        .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
        .where(CurriculumWeek.domain_id == new_domain.id)
    ) or 0
    questions_count = db.scalar(
        select(func.count(QuickCheckQuestion.id))
        .join(Concept, QuickCheckQuestion.concept_id == Concept.id)
        .join(CurriculumDay, Concept.day_id == CurriculumDay.id)
        .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
        .where(CurriculumWeek.domain_id == new_domain.id)
    ) or 0

    return DomainSyllabusSummary(
        id=new_domain.id,
        name=new_domain.name,
        description=new_domain.description or "",
        total_weeks=weeks_count,
        total_days=days_count,
        total_concepts=progress["total_concepts"],
        total_tasks=tasks_count,
        total_questions=questions_count,
        enrolled_students=0,
        progress=DomainProgressResponse(**progress),
    )


@router.post(
    "/concepts/{concept_id}/link-shared",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Link a concept to a source concept from another domain for content reuse",
)
def link_shared_concept_endpoint(
    concept_id: str,
    payload: LinkSharedConceptRequest,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    concept = domain_builder_service.link_shared_concept(
        db=db,
        concept_id=concept_id,
        source_concept_id=payload.source_concept_id,
        actor_user=current_user,
    )
    return {
        "id": concept.id,
        "title": concept.title,
        "shared_from_concept_id": concept.shared_from_concept_id,
        "status": concept.status,
        "message": f"Concept '{concept.title}' successfully linked to '{payload.source_concept_id}'.",
    }


@router.delete(
    "/concepts/{concept_id}/link-shared",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Unlink shared concept",
)
def unlink_shared_concept_endpoint(
    concept_id: str,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    concept = domain_builder_service.unlink_shared_concept(
        db=db,
        concept_id=concept_id,
        actor_user=current_user,
    )
    return {
        "id": concept.id,
        "title": concept.title,
        "shared_from_concept_id": None,
        "status": concept.status,
        "message": f"Concept '{concept.title}' unlinked from shared source.",
    }


@router.get(
    "/domains/{domain_id}/progress",
    response_model=DomainProgressResponse,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Get concept status progression for a domain",
)
def get_domain_progress_endpoint(
    domain_id: int,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> DomainProgressResponse:
    prog = domain_builder_service.get_domain_progress(db=db, domain_id=domain_id)
    return DomainProgressResponse(**prog)


# ----------------------------------------------------------------------
# Phase 2: Batch Generation & Quality Validation Endpoints
# ----------------------------------------------------------------------

@router.post(
    "/domains/{domain_id}/generate/estimate",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Estimate concept count, AI token usage, and time before starting batch synthesis",
)
def estimate_batch_generation_endpoint(
    domain_id: int,
    payload: BatchEstimateRequest,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    try:
        return batch_synthesis_service.estimate_generation_scope(
            db=db,
            domain_id=domain_id,
            scope=payload.scope,
            week_id=payload.week_id,
            concept_ids=payload.concept_ids,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=safe_validation_detail(
                exc,
                fallback="Invalid syllabus operation.",
                logger=logger,
                context="admin_syllabus",
            ),
        ) from exc


@router.post(
    "/domains/{domain_id}/generate/start",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Initiate background batch content generation with concurrency controls",
)
def start_batch_generation_endpoint(
    domain_id: int,
    payload: BatchStartRequest,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    try:
        return batch_synthesis_service.batch_manager.start_batch_job(
            domain_id=domain_id,
            scope=payload.scope,
            week_id=payload.week_id,
            concept_ids=payload.concept_ids,
            confirmed_multi_week=payload.confirmed_multi_week,
            actor_user=current_user,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=safe_validation_detail(
                exc,
                fallback="Invalid syllabus operation.",
                logger=logger,
                context="admin_syllabus",
            ),
        ) from exc


@router.post(
    "/domains/{domain_id}/generate/pause",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Pause the running batch content generation job",
)
def pause_batch_generation_endpoint(
    domain_id: int,
    current_user: User = Depends(require_head_admin),
) -> dict[str, Any]:
    try:
        return batch_synthesis_service.batch_manager.pause_batch_job(
            domain_id=domain_id,
            actor_user=current_user,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=safe_validation_detail(
                exc,
                fallback="Invalid syllabus operation.",
                logger=logger,
                context="admin_syllabus",
            ),
        ) from exc


@router.post(
    "/domains/{domain_id}/generate/resume",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Resume a paused batch content generation job",
)
def resume_batch_generation_endpoint(
    domain_id: int,
    current_user: User = Depends(require_head_admin),
) -> dict[str, Any]:
    try:
        return batch_synthesis_service.batch_manager.resume_batch_job(
            domain_id=domain_id,
            actor_user=current_user,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=safe_validation_detail(
                exc,
                fallback="Invalid syllabus operation.",
                logger=logger,
                context="admin_syllabus",
            ),
        ) from exc


@router.post(
    "/domains/{domain_id}/generate/cancel",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Cancel the active batch content generation job",
)
def cancel_batch_generation_endpoint(
    domain_id: int,
    current_user: User = Depends(require_head_admin),
) -> dict[str, Any]:
    try:
        return batch_synthesis_service.batch_manager.cancel_batch_job(
            domain_id=domain_id,
            actor_user=current_user,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=safe_validation_detail(
                exc,
                fallback="Invalid syllabus operation.",
                logger=logger,
                context="admin_syllabus",
            ),
        ) from exc


@router.get(
    "/domains/{domain_id}/generate/status",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Poll current batch generation progress and per-concept quality results",
)
def get_batch_generation_status_endpoint(
    domain_id: int,
    current_user: User = Depends(require_head_admin),
) -> dict[str, Any]:
    status_data = batch_synthesis_service.batch_manager.get_job_status(domain_id=domain_id)
    if not status_data:
        return {
            "status": "idle",
            "domain_id": domain_id,
            "progress_pct": 0.0,
            "total_items": 0,
            "completed_items": 0,
            "failed_items": 0,
            "current_concept_title": None,
            "concept_results": {},
        }
    return status_data


@router.get(
    "/concepts/{concept_id}/checks",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Run or retrieve quality check report for an individual concept",
)
def get_concept_quality_checks_endpoint(
    concept_id: str,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    try:
        return batch_synthesis_service.validate_existing_concept(db=db, concept_id=concept_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=safe_validation_detail(
                exc,
                fallback="Syllabus resource not found.",
                logger=logger,
                context="admin_syllabus",
            ),
        ) from exc


@router.post(
    "/concepts/{concept_id}/regenerate",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Individually regenerate and re-check a single concept",
)
def regenerate_single_concept_endpoint(
    concept_id: str,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    try:
        return batch_synthesis_service.regenerate_single_concept(
            db=db,
            concept_id=concept_id,
            actor_user=current_user,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=safe_validation_detail(
                exc,
                fallback="Syllabus resource not found.",
                logger=logger,
                context="admin_syllabus",
            ),
        ) from exc


# =========================================================================
# Phase 3: Review Queue & Publish Endpoints
# =========================================================================

@router.post(
    "/concepts/{concept_id}/approve",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Approve a drafted concept, setting status to 'reviewed'",
)
def approve_concept_endpoint(
    concept_id: str,
    payload: ConceptApproveRequest | None = None,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    try:
        return review_publish_service.approve_concept(
            db=db,
            concept_id=concept_id,
            actor_user=current_user,
            note=payload.note if payload else None,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=safe_validation_detail(
                exc,
                fallback="Invalid syllabus operation.",
                logger=logger,
                context="admin_syllabus",
            ),
        ) from exc


@router.post(
    "/concepts/{concept_id}/reject",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Reject a concept with feedback note, setting status to 'needs_content'",
)
def reject_concept_endpoint(
    concept_id: str,
    payload: ConceptRejectRequest,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    try:
        return review_publish_service.reject_concept(
            db=db,
            concept_id=concept_id,
            actor_user=current_user,
            note=payload.note,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=safe_validation_detail(
                exc,
                fallback="Invalid syllabus operation.",
                logger=logger,
                context="admin_syllabus",
            ),
        ) from exc


@router.put(
    "/concepts/{concept_id}/content",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Update concept content blocks, metadata, drills, or quick checks inline",
)
def update_concept_content_endpoint(
    concept_id: str,
    payload: ConceptInlineUpdateRequest,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    try:
        return review_publish_service.update_concept_content_inline(
            db=db,
            concept_id=concept_id,
            payload=payload.model_dump(exclude_unset=True),
            actor_user=current_user,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=safe_validation_detail(
                exc,
                fallback="Invalid syllabus operation.",
                logger=logger,
                context="admin_syllabus",
            ),
        ) from exc


@router.get(
    "/weeks/{week_id}/publish/validate",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Pre-flight validate whether a week satisfies publishing criteria",
)
def validate_week_publish_endpoint(
    week_id: int,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    try:
        return review_publish_service.validate_week_publish_readiness(db=db, week_id=week_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=safe_validation_detail(
                exc,
                fallback="Syllabus resource not found.",
                logger=logger,
                context="admin_syllabus",
            ),
        ) from exc


@router.post(
    "/weeks/{week_id}/publish",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Publish all reviewed concepts in a week and set week to published",
)
def publish_week_endpoint(
    week_id: int,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    try:
        return review_publish_service.publish_week(
            db=db,
            week_id=week_id,
            actor_user=current_user,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=safe_validation_detail(
                exc,
                fallback="Invalid syllabus operation.",
                logger=logger,
                context="admin_syllabus",
            ),
        ) from exc


@router.get(
    "/domains/{domain_id}/publish/validate",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Pre-flight validate whether an entire domain satisfies publishing criteria",
)
def validate_domain_publish_endpoint(
    domain_id: int,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    try:
        return review_publish_service.validate_domain_publish_readiness(db=db, domain_id=domain_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=safe_validation_detail(
                exc,
                fallback="Syllabus resource not found.",
                logger=logger,
                context="admin_syllabus",
            ),
        ) from exc


@router.post(
    "/domains/{domain_id}/publish",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Publish all reviewed weeks & concepts in a domain and tag syllabus version",
)
def publish_domain_endpoint(
    domain_id: int,
    payload: DomainPublishRequest | None = None,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    try:
        version_tag = payload.version_tag if payload else None
        return review_publish_service.publish_domain(
            db=db,
            domain_id=domain_id,
            actor_user=current_user,
            version_tag=version_tag,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=safe_validation_detail(
                exc,
                fallback="Invalid syllabus operation.",
                logger=logger,
                context="admin_syllabus",
            ),
        ) from exc


