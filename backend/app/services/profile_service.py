from datetime import datetime, timezone
from sqlalchemy.orm import Session
from sqlalchemy import select

from fastapi import HTTPException, status
from app.models.domain import Domain
from app.models.profile import Profile
from app.schemas.profile import ProfileUpsertRequest

ROLE_MAP = {
    "Web Developer": "Full Stack Web Developer",
    "Data/AI Beginner": "Data Analyst",
}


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

    serialized_self_rated = [
        s.model_dump() if hasattr(s, "model_dump") else s
        for s in data.self_rated_skills
    ]

    clean_course = (data.course or "").strip().lower()
    is_mca = clean_course == "mca" or clean_course.startswith("mca ") or "master of computer applications" in clean_course
    is_bca = clean_course == "bca" or clean_course.startswith("bca ") or "bachelor of computer applications" in clean_course

    degree_duration_years = data.degree_duration_years
    if degree_duration_years is None:
        if is_mca:
            degree_duration_years = 2
        elif is_bca:
            degree_duration_years = 3
        elif profile is not None:
            degree_duration_years = profile.degree_duration_years

    # Strict semester persistence (zero formula inference):
    # 1. If explicitly supplied in request, validate and store it.
    # 2. If existing profile update omits current_semester, preserve existing value exactly.
    # 3. If new profile omits current_semester, store None.
    # 4. Never derive actual semester using year_of_study * 2 - 1.
    if data.current_semester is not None:
        current_semester = data.current_semester
    elif profile is not None:
        current_semester = profile.current_semester
    else:
        current_semester = None

    if profile is None:
        profile = Profile(
            user_id=user_id,
            college_name=data.college_name,
            course=data.course,
            year_of_study=data.year_of_study,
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
        profile.college_name = data.college_name
        profile.course = data.course
        profile.year_of_study = data.year_of_study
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
        profile.updated_at = datetime.now(timezone.utc)

    # Multi-Semester Engine: Auto-generate StudentPath when onboarding is completed
    if profile.onboarding_completed and profile.domain_id:
        from app.models.user import User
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

    matched_domain = db.execute(
        select(Domain).where(Domain.id == new_domain_id)
    ).scalar_one_or_none()
    if not matched_domain:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Domain with ID {new_domain_id} does not exist.",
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
        }
    return {
        "onboarding_completed": bool(profile.onboarding_completed),
        "domain_id": profile.domain_id,
        "target_role": profile.target_role,
        "duration_months": profile.duration_months,
    }
