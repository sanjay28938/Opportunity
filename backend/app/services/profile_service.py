from datetime import datetime, timezone
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.models.profile import Profile
from app.schemas.profile import ProfileUpsertRequest


def get_profile_by_user_id(db: Session, user_id: int) -> Profile | None:
    """Fetches the profile belonging to a specific user ID."""
    statement = select(Profile).where(Profile.user_id == user_id)
    return db.execute(statement).scalar_one_or_none()


def upsert_profile(db: Session, user_id: int, data: ProfileUpsertRequest) -> Profile:
    """Creates a new profile or updates the existing profile for a user."""
    profile = get_profile_by_user_id(db, user_id)

    if profile is None:
        profile = Profile(
            user_id=user_id,
            college_name=data.college_name,
            course=data.course,
            year_of_study=data.year_of_study,
            skills=data.skills,
            interests=data.interests,
            target_role=data.target_role,
            hours_per_week=data.hours_per_week,
            short_goal=data.short_goal,
        )
        db.add(profile)
    else:
        profile.college_name = data.college_name
        profile.course = data.course
        profile.year_of_study = data.year_of_study
        profile.skills = data.skills
        profile.interests = data.interests
        profile.target_role = data.target_role
        profile.hours_per_week = data.hours_per_week
        profile.short_goal = data.short_goal
        profile.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(profile)
    return profile
