from datetime import datetime, timezone
from typing import Any
from sqlalchemy.orm import Session
from sqlalchemy import select

from fastapi import HTTPException, status
from app.models.audit_log import AuditLog
from app.models.domain import Domain
from app.models.profile import Profile
from app.models.user import User
from app.schemas.profile import ProfileUpsertRequest
from app.services.domain_registry import (
    DomainStatus,
    is_domain_enrollable,
    get_domain_registry_entry,
    get_domain_registry_entry_by_name,
    list_enrollable_registry_domains,
)

ACADEMIC_CONTEXT_ACTION = "PROFILE_ACADEMIC_CONTEXT"
DEFAULT_USABLE_WEEKS_PER_SEMESTER = 18
CALENDAR_MONTHS_PER_SEMESTER = 6
CALENDAR_WEEKS_PER_SEMESTER = 26

_STARTING_KNOWLEDGE_CANONICAL = {
    "beginner": "Beginner",
    "intermediate": "Intermediate",
    "advanced": "Advanced",
    "master": "Master",
}


def detect_degree_program(course: str | None) -> str | None:
    """Returns canonical 'BCA' or 'MCA' for recognized computer application degrees, else None."""
    clean_course = (course or "").strip().lower()
    if clean_course == "bca" or clean_course.startswith("bca ") or "bachelor of computer applications" in clean_course:
        return "BCA"
    if clean_course == "mca" or clean_course.startswith("mca ") or "master of computer applications" in clean_course:
        return "MCA"
    return None


def compute_semester_planning_metrics(
    course: str | None,
    degree_duration_years: int | None,
    current_semester: int | None,
    hours_per_week: int | None,
    usable_weeks_per_semester: int | None = None,
) -> dict[str, Any]:
    """Calculates authoritative BCA/MCA semester capacity and remaining semester counts."""
    program = detect_degree_program(course)
    if program == "BCA":
        resolved_years = 3
        total_semesters = 6
    elif program == "MCA":
        resolved_years = 2
        total_semesters = 4
    else:
        resolved_years = degree_duration_years
        total_semesters = (degree_duration_years * 2) if degree_duration_years else None

    remaining_semesters: int | None = None
    if (
        total_semesters is not None
        and current_semester is not None
        and 1 <= current_semester <= total_semesters
    ):
        remaining_semesters = total_semesters - current_semester + 1

    usable_weeks = (
        usable_weeks_per_semester
        if usable_weeks_per_semester is not None and 16 <= usable_weeks_per_semester <= 20
        else DEFAULT_USABLE_WEEKS_PER_SEMESTER
    )
    available_hours_per_sem = (
        usable_weeks * hours_per_week
        if hours_per_week is not None and hours_per_week > 0
        else None
    )
    total_available_hours = (
        remaining_semesters * available_hours_per_sem
        if remaining_semesters is not None and available_hours_per_sem is not None
        else None
    )

    return {
        "degree_duration_years": resolved_years,
        "total_semesters": total_semesters,
        "remaining_semesters": remaining_semesters,
        "usable_weeks_per_semester": usable_weeks,
        "available_study_hours_per_semester": available_hours_per_sem,
        "total_available_study_hours": total_available_hours,
        "calendar_months_per_semester": CALENDAR_MONTHS_PER_SEMESTER,
        "calendar_weeks_per_semester": CALENDAR_WEEKS_PER_SEMESTER,
    }


def get_profile_academic_context(db: Session, user_id: int) -> dict[str, Any]:
    """Retrieves persisted onboarding academic context (starting_knowledge & usable_weeks) without DB migrations."""
    log = db.execute(
        select(AuditLog)
        .where(
            AuditLog.action == ACADEMIC_CONTEXT_ACTION,
            AuditLog.target_user_id == user_id,
        )
        .order_by(AuditLog.id.desc())
        .limit(1)
    ).scalar_one_or_none()

    if not log or not isinstance(log.details_json, dict):
        return {
            "starting_knowledge": None,
            "usable_weeks_per_semester": DEFAULT_USABLE_WEEKS_PER_SEMESTER,
        }

    raw_sk = log.details_json.get("starting_knowledge")
    starting_knowledge = (
        _STARTING_KNOWLEDGE_CANONICAL.get(str(raw_sk).strip().lower())
        if raw_sk is not None
        else None
    )
    raw_weeks = log.details_json.get("usable_weeks_per_semester")
    usable_weeks = (
        int(raw_weeks)
        if isinstance(raw_weeks, int) and 16 <= raw_weeks <= 20
        else DEFAULT_USABLE_WEEKS_PER_SEMESTER
    )
    return {
        "starting_knowledge": starting_knowledge,
        "usable_weeks_per_semester": usable_weeks,
    }


def _save_profile_academic_context(
    db: Session,
    user_id: int,
    starting_knowledge: str | None,
    usable_weeks_per_semester: int,
) -> None:
    """Persists updated onboarding academic context using existing AuditLog table."""
    user = db.get(User, user_id)
    db.add(
        AuditLog(
            actor_user_id=user_id,
            actor_email=user.email if user else None,
            actor_role=user.role if user else "student",
            action=ACADEMIC_CONTEXT_ACTION,
            target_user_id=user_id,
            details_json={
                "starting_knowledge": starting_knowledge,
                "usable_weeks_per_semester": usable_weeks_per_semester,
            },
        )
    )


def serialize_profile_with_context(db: Session, profile: Profile) -> dict[str, Any]:
    """Serializes a Profile ORM model enriched with semester planning metrics and academic context."""
    ctx = get_profile_academic_context(db, profile.user_id)
    metrics = compute_semester_planning_metrics(
        course=profile.course,
        degree_duration_years=profile.degree_duration_years,
        current_semester=profile.current_semester,
        hours_per_week=profile.hours_per_week,
        usable_weeks_per_semester=ctx["usable_weeks_per_semester"],
    )
    return {
        "id": profile.id,
        "user_id": profile.user_id,
        "college_name": profile.college_name,
        "course": profile.course,
        "year_of_study": profile.year_of_study,
        "skills": list(profile.skills or []),
        "self_rated_skills": list(profile.self_rated_skills or []),
        "duration_months": profile.duration_months,
        "degree_duration_years": profile.degree_duration_years,
        "current_semester": profile.current_semester,
        "onboarding_completed": bool(profile.onboarding_completed),
        "interests": list(profile.interests or []),
        "target_role": profile.target_role,
        "domain_id": profile.domain_id,
        "hours_per_week": profile.hours_per_week,
        "usable_weeks_per_semester": metrics["usable_weeks_per_semester"],
        "starting_knowledge": ctx["starting_knowledge"],
        "total_semesters": metrics["total_semesters"],
        "remaining_semesters": metrics["remaining_semesters"],
        "available_study_hours_per_semester": metrics["available_study_hours_per_semester"],
        "total_available_study_hours": metrics["total_available_study_hours"],
        "calendar_months_per_semester": metrics["calendar_months_per_semester"],
        "calendar_weeks_per_semester": metrics["calendar_weeks_per_semester"],
        "short_goal": profile.short_goal,
        "created_at": profile.created_at,
        "updated_at": profile.updated_at,
    }

ROLE_MAP = {
    "Web Developer": "Full Stack Web Developer",
    "Data/AI Beginner": "Data Analyst",
}


def _authoring_domain_message(*domain_names: str | None) -> str:
    """Build a truthful authoring message from the current enrollable registry."""
    name = next((n for n in domain_names if n), "This track")
    active_names = ", ".join(e.name for e in list_enrollable_registry_domains())
    hint = f"Please select one of the active tracks: {active_names}." if active_names else "No domains are currently open for enrollment."
    return f"The {name} track is currently in authoring. {hint}"


def is_domain_in_authoring(domain_name: str | None) -> bool:
    """Returns True only when the authoritative registry marks a domain as authoring-only."""
    if not domain_name:
        return False
    entry = get_domain_registry_entry_by_name(domain_name.strip())
    return bool(entry and entry.status == DomainStatus.AUTHORING_ONLY)


def get_profile_by_user_id(db: Session, user_id: int) -> Profile | None:
    """Fetches the profile belonging to a specific user ID."""
    statement = select(Profile).where(Profile.user_id == user_id)
    return db.execute(statement).scalar_one_or_none()


def upsert_profile(db: Session, user_id: int, data: ProfileUpsertRequest) -> Profile:
    """Creates a new profile or updates the existing profile for a user."""
    profile = get_profile_by_user_id(db, user_id)

    target_role = ROLE_MAP.get(data.target_role, data.target_role)
    domain_id = data.domain_id

    if domain_id is not None:
        can_enroll, enroll_reason = is_domain_enrollable(domain_id)
        if get_domain_registry_entry(domain_id) is not None and not can_enroll:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=enroll_reason,
            )
        matched_domain = db.execute(
            select(Domain).where(Domain.id == domain_id)
        ).scalar_one_or_none()
        if not matched_domain:
            raise HTTPException(
                status_code=422,
                detail=f"Domain ID {domain_id} not found.",
            )
        target_role = matched_domain.name
    else:
        matched_domain = db.execute(
            select(Domain).where(Domain.name.ilike(target_role))
        ).scalar_one_or_none()
        if not matched_domain:
            raise HTTPException(
                status_code=422,
                detail=f"Invalid target role or domain '{data.target_role}'. Please choose an active domain.",
            )
        domain_id = matched_domain.id
        target_role = matched_domain.name
        can_enroll, enroll_reason = is_domain_enrollable(domain_id)
        if not can_enroll and enroll_reason:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=enroll_reason,
            )

    if is_domain_in_authoring(target_role) or (matched_domain and is_domain_in_authoring(matched_domain.name)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=_authoring_domain_message(target_role, matched_domain.name if matched_domain else None),
        )

    serialized_self_rated = [
        s.model_dump() if hasattr(s, "model_dump") else s
        for s in data.self_rated_skills
    ]

    degree_program = detect_degree_program(data.course)
    is_mca = degree_program == "MCA"
    is_bca = degree_program == "BCA"

    degree_duration_years = data.degree_duration_years
    if degree_duration_years is None:
        if is_mca:
            degree_duration_years = 2
        elif is_bca:
            degree_duration_years = 3
        elif profile is not None:
            degree_duration_years = profile.degree_duration_years

    # Strict semester persistence (zero formula inference):
    # 1. If explicitly supplied in request, validate, store it, and sync BCA/MCA year_of_study.
    # 2. If existing profile update omits current_semester, preserve existing value ONLY when
    #    still valid for the selected degree; reset invalid cross-degree semester to None.
    # 3. If new profile omits current_semester, store None.
    # 4. Never derive actual semester using year_of_study * 2 - 1.
    resolved_year_of_study = data.year_of_study
    if data.current_semester is not None:
        current_semester = data.current_semester
        if is_bca or is_mca:
            resolved_year_of_study = (current_semester + 1) // 2
    elif profile is not None:
        existing_sem = profile.current_semester
        if existing_sem is not None and ((is_mca and existing_sem > 4) or (is_bca and existing_sem > 6)):
            current_semester = None
        else:
            current_semester = existing_sem
            if current_semester is not None and (is_bca or is_mca):
                resolved_year_of_study = (current_semester + 1) // 2
    else:
        current_semester = None

    prior_ctx = get_profile_academic_context(db, user_id) if profile is not None else {
        "starting_knowledge": None,
        "usable_weeks_per_semester": DEFAULT_USABLE_WEEKS_PER_SEMESTER,
    }
    resolved_starting_knowledge = (
        data.starting_knowledge
        if data.starting_knowledge is not None
        else prior_ctx["starting_knowledge"]
    )
    resolved_usable_weeks = (
        data.usable_weeks_per_semester
        if data.usable_weeks_per_semester is not None
        else prior_ctx["usable_weeks_per_semester"]
    )
    should_record_context = (
        data.starting_knowledge is not None
        or data.usable_weeks_per_semester is not None
    )

    from app.models.college import College
    from app.services import admission_service

    student_user = db.get(User, user_id)
    if student_user and student_user.role == "student":
        domain_ok, domain_reason = admission_service.is_domain_enabled_for_college(
            db, student_user.college_id, domain_id
        )
        if not domain_ok:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=domain_reason or "Selected domain is disabled for your college.",
            )

    authoritative_college_name = data.college_name
    if student_user and student_user.role == "student" and student_user.college_id is not None:
        assigned_college = db.get(College, student_user.college_id)
        if assigned_college:
            authoritative_college_name = assigned_college.name

    if profile is None:
        profile = Profile(
            user_id=user_id,
            college_name=authoritative_college_name,
            course=data.course,
            year_of_study=resolved_year_of_study,
            degree_duration_years=degree_duration_years,
            current_semester=current_semester,
            skills=data.skills,
            self_rated_skills=serialized_self_rated,
            duration_months=data.duration_months,
            onboarding_completed=data.onboarding_completed,
            interests=data.interests,
            target_role=target_role,
            domain_id=domain_id,
            hours_per_week=data.hours_per_week,
            short_goal=data.short_goal,
        )
        db.add(profile)
    else:
        profile.college_name = authoritative_college_name
        profile.course = data.course
        profile.year_of_study = resolved_year_of_study
        profile.degree_duration_years = degree_duration_years
        profile.current_semester = current_semester
        profile.skills = data.skills
        profile.self_rated_skills = serialized_self_rated
        profile.duration_months = data.duration_months
        profile.onboarding_completed = data.onboarding_completed
        profile.interests = data.interests
        profile.target_role = target_role
        profile.domain_id = domain_id
        profile.hours_per_week = data.hours_per_week
        if "short_goal" in data.model_fields_set:
            profile.short_goal = data.short_goal
        profile.updated_at = datetime.now(timezone.utc)

    if should_record_context:
        _save_profile_academic_context(
            db=db,
            user_id=user_id,
            starting_knowledge=resolved_starting_knowledge,
            usable_weeks_per_semester=resolved_usable_weeks,
        )

    # Multi-Semester Engine: Auto-generate StudentPath when onboarding is completed
    if profile.onboarding_completed and profile.domain_id:
        from app.services.curriculum_splitter_service import generate_student_path

        user = db.get(User, user_id)
        college_id = user.college_id if user else None
        p_code = "MCA" if "mca" in (profile.course or "").lower() else "BCA"
        max_yr = 2 if p_code == "MCA" else 3
        clamped_yr = min(max_yr, max(1, profile.year_of_study))

        try:
            generate_student_path(
                db=db,
                student_id=user_id,
                domain_id=profile.domain_id,
                program_code=p_code,
                year_of_study=clamped_yr,
                college_id=college_id,
            )
        except Exception as e:
            import logging
            logging.getLogger("opportunity.profile_service").warning(
                f"Could not auto-generate student path for user {user_id}: {e}"
            )

    db.commit()
    db.refresh(profile)
    return profile


def change_student_domain(db: Session, user_id: int, new_domain_id: int) -> Profile:
    """Switches the student's domain track, resets onboarding status to allow skill rating,

    while keeping historical plans intact.
    """
    profile = get_profile_by_user_id(db, user_id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student profile not found. Please complete profile onboarding first.",
        )

    can_enroll, enroll_reason = is_domain_enrollable(new_domain_id)
    if get_domain_registry_entry(new_domain_id) is not None and not can_enroll:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=enroll_reason,
        )

    matched_domain = db.execute(
        select(Domain).where(Domain.id == new_domain_id)
    ).scalar_one_or_none()
    if not matched_domain:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Domain with ID {new_domain_id} does not exist.",
        )

    if is_domain_in_authoring(matched_domain.name):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=_authoring_domain_message(matched_domain.name),
        )

    from app.services import admission_service

    student_user = db.get(User, user_id)
    if student_user and student_user.role == "student":
        domain_ok, domain_reason = admission_service.is_domain_enabled_for_college(
            db, student_user.college_id, matched_domain.id
        )
        if not domain_ok:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=domain_reason or "Selected domain is disabled for your college.",
            )

    profile.domain_id = matched_domain.id
    profile.target_role = matched_domain.name
    profile.onboarding_completed = False
    profile.self_rated_skills = []
    profile.updated_at = datetime.now(timezone.utc)

    # Archive previous active multi-semester paths (preserving completed sets and history)
    from app.models.curriculum_engine import StudentPath
    prev_paths = db.execute(
        select(StudentPath).where(
            StudentPath.student_id == user_id,
            StudentPath.status == "active",
        )
    ).scalars().all()
    for p in prev_paths:
        p.status = "archived"
        p.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(profile)

    return profile


def get_onboarding_status(db: Session, user_id: int) -> dict:
    """Returns whether onboarding is completed for the user and current domain."""
    profile = get_profile_by_user_id(db, user_id)
    if not profile:
        return {
            "onboarding_completed": False,
            "domain_id": None,
            "target_role": None,
            "duration_months": None,
            "current_semester": None,
            "degree_duration_years": None,
            "hours_per_week": None,
            "usable_weeks_per_semester": DEFAULT_USABLE_WEEKS_PER_SEMESTER,
            "remaining_semesters": None,
            "starting_knowledge": None,
        }
    enriched = serialize_profile_with_context(db, profile)
    return {
        "onboarding_completed": bool(profile.onboarding_completed),
        "domain_id": profile.domain_id,
        "target_role": profile.target_role,
        "duration_months": profile.duration_months,
        "current_semester": enriched["current_semester"],
        "degree_duration_years": enriched["degree_duration_years"],
        "hours_per_week": enriched["hours_per_week"],
        "usable_weeks_per_semester": enriched["usable_weeks_per_semester"],
        "remaining_semesters": enriched["remaining_semesters"],
        "starting_knowledge": enriched["starting_knowledge"],
    }
