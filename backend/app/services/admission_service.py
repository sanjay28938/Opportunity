"""Student Admission Review, Verified College Assignment, and College Domain/Set Release Service."""

from __future__ import annotations

from datetime import datetime, timezone
import re
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.admission import (
    ADMISSION_STATUS_APPROVED,
    ADMISSION_STATUS_PENDING,
    ADMISSION_STATUS_REJECTED,
    ADMISSION_STATUS_SUSPENDED,
    CollegeDomainAccess,
    CollegeLearningSetRelease,
    StudentAdmissionApplication,
)
from app.models.audit_log import AuditLog
from app.models.college import College
from app.models.curriculum_engine import StudentPath, StudentPathSet
from app.models.domain import Domain
from app.models.profile import Profile
from app.models.user import User
from app.services.audit_service import log_event
from app.services.auth_service import invalidate_user_tokens
from app.services.domain_registry import (
    DomainStatus,
    get_domain_registry_entry,
    get_domain_registry_entry_by_name,
)

DEFAULT_SET_COUNT = 4
_REG_NO_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9/_-]{1,62}$")

_ACCESS_AUDIT_ACTIONS = (
    "student_application_submitted",
    "student_admission_approved",
    "student_admission_rejected",
    "student_admission_suspended",
    "student_admission_reapproved",
    "student_college_transferred",
    "college_domain_enabled",
    "college_domain_disabled",
    "college_learning_set_unlocked",
    "college_learning_set_locked",
    "college_learning_set_scheduled",
)


def _as_utc(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    return value if value.tzinfo is not None else value.replace(tzinfo=timezone.utc)


def normalize_registration_number(raw_value: str) -> str:
    cleaned = re.sub(r"\s+", "", (raw_value or "").strip()).upper()
    if not _REG_NO_PATTERN.match(cleaned):
        raise ValueError(
            "University registration number must be 2 to 63 characters using letters, numbers, '/', '-', or '_'."
        )
    return cleaned


def resolve_campus_code_for_admission(
    db: Session, campus_code: str | None
) -> tuple[str, College | None, str]:
    """Validate whether a submitted campus code maps uniquely to an active college."""
    code_upper = (campus_code or "").strip().upper()
    if not code_upper or len(code_upper) < 2:
        return ("unmapped", None, "Submitted campus code is empty or malformed.")

    matches = list(
        db.execute(
            select(College).where(func.upper(College.college_code) == code_upper)
        ).scalars().all()
    )
    if not matches:
        return (
            "unmapped",
            None,
            f"Campus code '{code_upper}' does not match any registered institution.",
        )
    if len(matches) > 1:
        return (
            "ambiguous",
            None,
            f"Campus code '{code_upper}' is ambiguous across multiple college records.",
        )
    college = matches[0]
    if college.status != "active":
        return (
            "inactive_college",
            college,
            f"College '{college.name}' ({college.college_code}) is currently inactive and cannot admit students.",
        )
    return (
        "matched_active",
        college,
        f"Verified active college: {college.name} ({college.college_code}).",
    )


def create_application_for_signup(
    db: Session,
    *,
    user: User,
    submitted_college_code: str,
    university_registration_number: str,
    commit: bool = True,
) -> StudentAdmissionApplication:
    """Create a PENDING_APPROVAL admission application row during student registration."""
    code_upper = submitted_college_code.strip().upper()
    reg_no = normalize_registration_number(university_registration_number)
    _status_key, _college, validation_msg = resolve_campus_code_for_admission(db, code_upper)

    application = StudentAdmissionApplication(
        user_id=user.id,
        submitted_full_name=user.full_name,
        submitted_email=user.email,
        university_registration_number=reg_no,
        submitted_college_code=code_upper,
        status=ADMISSION_STATUS_PENDING,
        assigned_college_id=None,
        validation_note=validation_msg,
    )
    db.add(application)
    db.flush()

    db.add(
        AuditLog(
            actor_user_id=user.id,
            actor_email=user.email,
            actor_role=user.role,
            action="student_application_submitted",
            target_user_id=user.id,
            target_college_id=None,
            details_json={
                "university_registration_number": reg_no,
                "submitted_college_code": code_upper,
                "campus_code_status": _status_key,
            },
        )
    )
    if commit:
        db.commit()
        db.refresh(application)
    else:
        db.flush()
    return application


def get_student_admission_status(db: Session, user: User) -> dict[str, Any]:
    app = db.execute(
        select(StudentAdmissionApplication).where(StudentAdmissionApplication.user_id == user.id)
    ).scalar_one_or_none()
    college = db.get(College, user.college_id) if user.college_id else None
    adm_status = getattr(user, "admission_status", ADMISSION_STATUS_APPROVED)

    if adm_status == ADMISSION_STATUS_APPROVED:
        msg = (
            f"Your admission is approved for {college.name}. You may proceed with onboarding and learning."
            if college
            else "Your account is approved."
        )
    elif adm_status == ADMISSION_STATUS_REJECTED:
        reason = app.decision_reason if app and app.decision_reason else "Application was not approved by administration."
        msg = f"Your admission application was declined: {reason}"
    elif adm_status == ADMISSION_STATUS_SUSPENDED:
        reason = app.decision_reason if app and app.decision_reason else "Access has been temporarily suspended by Head Admin."
        msg = f"Your student access is currently suspended: {reason}"
    else:
        msg = (
            "Your registration has been received and is awaiting Head Admin approval "
            "before onboarding, diagnostic exams, and learning sets are unlocked."
        )

    return {
        "user_id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "university_registration_number": user.university_registration_number or (app.university_registration_number if app else None),
        "submitted_college_code": app.submitted_college_code if app else (college.college_code if college else None),
        "admission_status": adm_status,
        "college_id": user.college_id,
        "college_name": college.name if college else None,
        "decision_reason": app.decision_reason if app else None,
        "reviewed_at": app.reviewed_at if app else None,
        "created_at": app.created_at if app else user.created_at,
        "message": msg,
    }


def _serialize_application(db: Session, app: StudentAdmissionApplication) -> dict[str, Any]:
    campus_status, matched_college, validation_msg = resolve_campus_code_for_admission(
        db, app.submitted_college_code
    )
    assigned_college = db.get(College, app.assigned_college_id) if app.assigned_college_id else None
    reviewer = db.get(User, app.reviewed_by_user_id) if app.reviewed_by_user_id else None
    return {
        "id": app.id,
        "user_id": app.user_id,
        "full_name": app.submitted_full_name,
        "email": app.submitted_email,
        "university_registration_number": app.university_registration_number,
        "submitted_college_code": app.submitted_college_code,
        "status": app.status,
        "campus_code_status": campus_status,
        "matched_college_id": matched_college.id if matched_college else None,
        "matched_college_name": matched_college.name if matched_college else None,
        "validation_message": validation_msg,
        "assigned_college_id": app.assigned_college_id,
        "assigned_college_name": assigned_college.name if assigned_college else None,
        "reviewed_by_user_id": app.reviewed_by_user_id,
        "reviewed_by_email": reviewer.email if reviewer else None,
        "reviewed_at": app.reviewed_at,
        "decision_reason": app.decision_reason,
        "created_at": app.created_at,
        "updated_at": app.updated_at,
    }


def list_student_applications(
    db: Session,
    *,
    status_filter: str | None = None,
    search: str | None = None,
    page: int = 1,
    page_size: int = 25,
) -> dict[str, Any]:
    page = max(1, page)
    page_size = max(1, min(page_size, 100))

    base_q = select(StudentAdmissionApplication)
    if status_filter and status_filter.strip().upper() != "ALL":
        base_q = base_q.where(StudentAdmissionApplication.status == status_filter.strip().upper())
    if search and search.strip():
        term = f"%{search.strip()}%"
        base_q = base_q.where(
            or_(
                StudentAdmissionApplication.submitted_full_name.ilike(term),
                StudentAdmissionApplication.submitted_email.ilike(term),
                StudentAdmissionApplication.university_registration_number.ilike(term),
                StudentAdmissionApplication.submitted_college_code.ilike(term),
            )
        )

    total = db.execute(select(func.count()).select_from(base_q.subquery())).scalar() or 0
    rows = list(
        db.execute(
            base_q.order_by(StudentAdmissionApplication.created_at.desc(), StudentAdmissionApplication.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        ).scalars().all()
    )

    counts = dict(
        db.execute(
            select(StudentAdmissionApplication.status, func.count(StudentAdmissionApplication.id))
            .group_by(StudentAdmissionApplication.status)
        ).all()
    )

    return {
        "items": [_serialize_application(db, r) for r in rows],
        "total": int(total),
        "page": page,
        "page_size": page_size,
        "pending_count": int(counts.get(ADMISSION_STATUS_PENDING, 0)),
        "approved_count": int(counts.get(ADMISSION_STATUS_APPROVED, 0)),
        "rejected_count": int(counts.get(ADMISSION_STATUS_REJECTED, 0)),
        "suspended_count": int(counts.get(ADMISSION_STATUS_SUSPENDED, 0)),
    }


def approve_student_application(
    db: Session,
    *,
    application_id: int,
    admin_user: User,
    note: str | None = None,
) -> dict[str, Any]:
    """Atomically and idempotently approve a pending student application after validating campus code."""
    app = db.execute(
        select(StudentAdmissionApplication).where(StudentAdmissionApplication.id == application_id)
    ).scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student admission application not found.")

    student = db.get(User, app.user_id)
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student user account no longer exists.")

    campus_status, college, validation_msg = resolve_campus_code_for_admission(
        db, app.submitted_college_code
    )
    if campus_status != "matched_active" or college is None:
        # Keep pending; never assign fallback college.
        app.validation_note = validation_msg
        if app.status != ADMISSION_STATUS_PENDING:
            app.status = ADMISSION_STATUS_PENDING
            student.admission_status = ADMISSION_STATUS_PENDING
            student.college_id = None
        db.commit()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=validation_msg)

    # Idempotency: repeated approval for the exact same active college leaves state consistent.
    if (
        app.status == ADMISSION_STATUS_APPROVED
        and student.admission_status == ADMISSION_STATUS_APPROVED
        and student.college_id == college.id
        and app.assigned_college_id == college.id
    ):
        return _serialize_application(db, app)

    if app.status in (ADMISSION_STATUS_REJECTED, ADMISSION_STATUS_SUSPENDED):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Application is currently '{app.status}'. Use reactivation/re-approval to restore access.",
        )

    now = datetime.now(timezone.utc)
    app.status = ADMISSION_STATUS_APPROVED
    app.assigned_college_id = college.id
    app.reviewed_by_user_id = admin_user.id
    app.reviewed_at = now
    app.decision_reason = (note.strip() if note and note.strip() else None)
    app.validation_note = validation_msg

    student.college_id = college.id
    student.admission_status = ADMISSION_STATUS_APPROVED

    profile = db.execute(select(Profile).where(Profile.user_id == student.id)).scalar_one_or_none()
    if profile:
        profile.college_name = college.name

    log_event(
        db,
        action="student_admission_approved",
        actor_user=admin_user,
        target_user_id=student.id,
        target_college_id=college.id,
        details={
            "application_id": app.id,
            "submitted_college_code": app.submitted_college_code,
            "assigned_college_id": college.id,
            "assigned_college_name": college.name,
            "university_registration_number": app.university_registration_number,
        },
    )
    db.refresh(app)
    return _serialize_application(db, app)


def reactivate_student_application(
    db: Session,
    *,
    application_id: int,
    admin_user: User,
    note: str | None = None,
) -> dict[str, Any]:
    """Re-approve a previously rejected or suspended student application."""
    app = db.execute(
        select(StudentAdmissionApplication).where(StudentAdmissionApplication.id == application_id)
    ).scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student admission application not found.")
    student = db.get(User, app.user_id)
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student user account no longer exists.")

    campus_status, college, validation_msg = resolve_campus_code_for_admission(
        db, app.submitted_college_code
    )
    if campus_status != "matched_active" or college is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=validation_msg)

    if app.status == ADMISSION_STATUS_APPROVED and student.admission_status == ADMISSION_STATUS_APPROVED:
        return _serialize_application(db, app)

    prev_status = app.status
    now = datetime.now(timezone.utc)
    app.status = ADMISSION_STATUS_APPROVED
    app.assigned_college_id = college.id
    app.reviewed_by_user_id = admin_user.id
    app.reviewed_at = now
    app.decision_reason = (note.strip() if note and note.strip() else None)
    app.validation_note = validation_msg

    student.college_id = college.id
    student.admission_status = ADMISSION_STATUS_APPROVED

    profile = db.execute(select(Profile).where(Profile.user_id == student.id)).scalar_one_or_none()
    if profile:
        profile.college_name = college.name

    log_event(
        db,
        action="student_admission_reapproved",
        actor_user=admin_user,
        target_user_id=student.id,
        target_college_id=college.id,
        details={
            "application_id": app.id,
            "previous_status": prev_status,
            "assigned_college_id": college.id,
            "note": app.decision_reason,
        },
    )
    db.refresh(app)
    return _serialize_application(db, app)


def reject_student_application(
    db: Session,
    *,
    application_id: int,
    admin_user: User,
    reason: str | None = None,
) -> dict[str, Any]:
    app = db.execute(
        select(StudentAdmissionApplication).where(StudentAdmissionApplication.id == application_id)
    ).scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student admission application not found.")
    student = db.get(User, app.user_id)
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student user account no longer exists.")

    if app.status == ADMISSION_STATUS_REJECTED and student.admission_status == ADMISSION_STATUS_REJECTED:
        return _serialize_application(db, app)

    now = datetime.now(timezone.utc)
    clean_reason = reason.strip() if reason and reason.strip() else "Application did not meet campus verification requirements."
    app.status = ADMISSION_STATUS_REJECTED
    app.assigned_college_id = None
    app.reviewed_by_user_id = admin_user.id
    app.reviewed_at = now
    app.decision_reason = clean_reason

    student.college_id = None
    student.admission_status = ADMISSION_STATUS_REJECTED
    invalidate_user_tokens(db, student.id, commit=False)

    log_event(
        db,
        action="student_admission_rejected",
        actor_user=admin_user,
        target_user_id=student.id,
        target_college_id=None,
        details={
            "application_id": app.id,
            "submitted_college_code": app.submitted_college_code,
            "reason": clean_reason,
        },
    )
    db.refresh(app)
    return _serialize_application(db, app)


def suspend_student_application(
    db: Session,
    *,
    application_id: int,
    admin_user: User,
    reason: str | None = None,
) -> dict[str, Any]:
    app = db.execute(
        select(StudentAdmissionApplication).where(StudentAdmissionApplication.id == application_id)
    ).scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student admission application not found.")
    student = db.get(User, app.user_id)
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student user account no longer exists.")

    if app.status == ADMISSION_STATUS_SUSPENDED and student.admission_status == ADMISSION_STATUS_SUSPENDED:
        return _serialize_application(db, app)

    now = datetime.now(timezone.utc)
    clean_reason = reason.strip() if reason and reason.strip() else "Approval suspended by Head Admin."
    prev_college_id = student.college_id
    app.status = ADMISSION_STATUS_SUSPENDED
    app.reviewed_by_user_id = admin_user.id
    app.reviewed_at = now
    app.decision_reason = clean_reason

    student.admission_status = ADMISSION_STATUS_SUSPENDED
    invalidate_user_tokens(db, student.id, commit=False)

    log_event(
        db,
        action="student_admission_suspended",
        actor_user=admin_user,
        target_user_id=student.id,
        target_college_id=prev_college_id,
        details={
            "application_id": app.id,
            "previous_college_id": prev_college_id,
            "reason": clean_reason,
        },
    )
    db.refresh(app)
    return _serialize_application(db, app)


def transfer_student_college(
    db: Session,
    *,
    student_user_id: int,
    admin_user: User,
    target_college_id: int | None = None,
    college_code: str | None = None,
    reason: str,
) -> dict[str, Any]:
    """Explicit Head Admin action to transfer a student to another active verified college."""
    student = db.execute(
        select(User).where(User.id == student_user_id, User.role == "student")
    ).scalar_one_or_none()
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student account not found.")

    if target_college_id is not None:
        target_college = db.get(College, target_college_id)
        if not target_college or target_college.status != "active":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Target college is invalid or inactive.",
            )
    elif college_code:
        campus_status, target_college, validation_msg = resolve_campus_code_for_admission(db, college_code)
        if campus_status != "matched_active" or not target_college:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=validation_msg)
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide either target_college_id or an active college_code.",
        )

    previous_college_id = student.college_id
    student.college_id = target_college.id
    student.admission_status = ADMISSION_STATUS_APPROVED

    app = db.execute(
        select(StudentAdmissionApplication).where(StudentAdmissionApplication.user_id == student.id)
    ).scalar_one_or_none()
    now = datetime.now(timezone.utc)
    if app:
        app.status = ADMISSION_STATUS_APPROVED
        app.assigned_college_id = target_college.id
        app.submitted_college_code = target_college.college_code
        app.reviewed_by_user_id = admin_user.id
        app.reviewed_at = now
        app.decision_reason = f"College transfer: {reason.strip()}"
        app.validation_note = f"Transferred to verified active college: {target_college.name}"

    profile = db.execute(select(Profile).where(Profile.user_id == student.id)).scalar_one_or_none()
    if profile:
        profile.college_name = target_college.name

    log_event(
        db,
        action="student_college_transferred",
        actor_user=admin_user,
        target_user_id=student.id,
        target_college_id=target_college.id,
        details={
            "previous_college_id": previous_college_id,
            "new_college_id": target_college.id,
            "new_college_name": target_college.name,
            "reason": reason.strip(),
        },
    )
    return {
        "user_id": student.id,
        "previous_college_id": previous_college_id,
        "college_id": target_college.id,
        "college_name": target_college.name,
        "admission_status": student.admission_status,
        "message": f"Transferred student to {target_college.name}.",
    }


# ---------------------------------------------------------------------------
# Per-College Domain Enablement & Learning Set Releases
# ---------------------------------------------------------------------------

def _is_registry_domain_active(domain: Domain) -> tuple[bool, str]:
    entry = get_domain_registry_entry(domain.id) or get_domain_registry_entry_by_name(domain.name)
    if entry:
        return entry.is_enrollable and entry.status != DomainStatus.AUTHORING_ONLY, entry.status.value
    if "forward deployed" in domain.name.lower():
        return False, DomainStatus.AUTHORING_ONLY.value
    return True, DomainStatus.ACTIVE.value


def is_domain_enabled_for_college(
    db: Session, college_id: int | None, domain_id: int
) -> tuple[bool, str | None]:
    """Server-side check whether a domain is active in platform AND enabled for the student's college."""
    domain = db.get(Domain, domain_id)
    if not domain:
        return False, f"Domain ID {domain_id} not found."

    registry_active, _reg_status = _is_registry_domain_active(domain)
    if not registry_active:
        return (
            False,
            f"The {domain.name} track is currently in authoring and not yet open for student enrollment.",
        )

    if college_id is not None:
        override = db.execute(
            select(CollegeDomainAccess).where(
                CollegeDomainAccess.college_id == college_id,
                CollegeDomainAccess.domain_id == domain_id,
            )
        ).scalar_one_or_none()
        if override is not None and not override.is_enabled:
            return (
                False,
                f"The {domain.name} track is currently disabled for your assigned college.",
            )

    return True, None


def get_effective_set_status_for_college(
    db: Session,
    college_id: int | None,
    domain_id: int,
    set_number: int,
) -> dict[str, Any]:
    """Returns effective unlock state for (college_id, domain_id, set_number)."""
    row = None
    if college_id is not None:
        row = db.execute(
            select(CollegeLearningSetRelease).where(
                CollegeLearningSetRelease.college_id == college_id,
                CollegeLearningSetRelease.domain_id == domain_id,
                CollegeLearningSetRelease.set_number == set_number,
            )
        ).scalar_one_or_none()

    now = datetime.now(timezone.utc)
    if row is not None:
        sched = _as_utc(row.scheduled_release_at)
        if row.status == "unlocked":
            return {
                "status": "unlocked",
                "effective_unlocked": True,
                "scheduled_release_at": row.scheduled_release_at,
                "released_at": row.released_at,
                "has_explicit_override": True,
            }
        if row.status == "scheduled" and sched is not None and sched <= now:
            return {
                "status": "unlocked",
                "effective_unlocked": True,
                "scheduled_release_at": row.scheduled_release_at,
                "released_at": row.released_at or row.scheduled_release_at,
                "has_explicit_override": True,
            }
        return {
            "status": row.status,
            "effective_unlocked": False,
            "scheduled_release_at": row.scheduled_release_at,
            "released_at": row.released_at,
            "has_explicit_override": True,
        }

    # No explicit override row exists yet: Set 1 defaults to unlocked; Sets 2..4 default to locked.
    is_set_1 = set_number == 1
    return {
        "status": "unlocked" if is_set_1 else "locked",
        "effective_unlocked": is_set_1,
        "scheduled_release_at": None,
        "released_at": None,
        "has_explicit_override": False,
    }


def is_set_unlocked_for_student(
    db: Session,
    *,
    user_id: int,
    college_id: int | None,
    domain_id: int,
    set_number: int,
) -> tuple[bool, str | None]:
    """Determine if a student can access `set_number` in `domain_id` based on their college release + earned rollover."""
    domain_ok, domain_reason = is_domain_enabled_for_college(db, college_id, domain_id)
    if not domain_ok:
        return False, domain_reason

    college_state = get_effective_set_status_for_college(db, college_id, domain_id, set_number)
    if college_state["has_explicit_override"]:
        if college_state["effective_unlocked"]:
            return True, None
        return (
            False,
            f"Learning Set {set_number} is currently {college_state['status']} for your college and cannot be accessed yet.",
        )

    if college_state["effective_unlocked"]:
        return True, None

    # No explicit college override on Sets 2..4: check if the student's own StudentPathSet rolled over cleanly.
    student_set = db.execute(
        select(StudentPathSet)
        .join(StudentPath, StudentPathSet.path_id == StudentPath.id)
        .where(
            StudentPath.student_id == user_id,
            StudentPath.domain_id == domain_id,
            StudentPath.status.in_(["active", "completed"]),
            StudentPathSet.set_number == set_number,
        )
    ).scalars().first()
    if student_set and student_set.status in ("unlocked", "completed"):
        return True, None

    return (
        False,
        f"Learning Set {set_number} is currently locked for your college.",
    )


def map_week_number_to_set_number(
    db: Session,
    *,
    user_id: int,
    domain_id: int,
    week_number: int,
) -> int:
    """Resolve which learning set (1..4) owns `week_number` (`1..26`)."""
    unit_order = week_number - 1
    active_path = db.execute(
        select(StudentPath)
        .where(
            StudentPath.student_id == user_id,
            StudentPath.domain_id == domain_id,
            StudentPath.status.in_(["active", "completed"]),
        )
        .order_by(StudentPath.created_at.desc())
    ).scalars().first()

    if active_path and active_path.path_sets:
        from app.models.curriculum_engine import CurriculumUnit

        units_by_id = {
            u.id: u.order_index
            for u in db.execute(
                select(CurriculumUnit).where(CurriculumUnit.domain_id == domain_id)
            ).scalars().all()
        }
        for s in sorted(active_path.path_sets, key=lambda x: x.set_number):
            for uid in (s.unit_ids or []):
                if units_by_id.get(uid) == unit_order:
                    return int(s.set_number)

    # Deterministic 4-set partition across the 26-week curriculum
    if week_number <= 7:
        return 1
    if week_number <= 13:
        return 2
    if week_number <= 20:
        return 3
    return 4


def get_college_access_overview(db: Session, college_id: int) -> dict[str, Any]:
    college = db.get(College, college_id)
    if not college:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="College not found.")

    domains = list(db.execute(select(Domain).order_by(Domain.id.asc())).scalars().all())
    domain_overrides = {
        row.domain_id: row
        for row in db.execute(
            select(CollegeDomainAccess).where(CollegeDomainAccess.college_id == college_id)
        ).scalars().all()
    }

    domain_items: list[dict[str, Any]] = []
    set_items: list[dict[str, Any]] = []
    for d in domains:
        registry_active, registry_status = _is_registry_domain_active(d)
        ov = domain_overrides.get(d.id)
        college_enabled = ov.is_enabled if ov is not None else registry_active
        domain_items.append(
            {
                "domain_id": d.id,
                "domain_name": d.name,
                "description": d.description,
                "registry_status": registry_status,
                "is_enrollable": registry_active,
                "college_enabled": bool(college_enabled),
                "has_override": ov is not None,
                "updated_at": ov.updated_at if ov is not None else None,
            }
        )
        if registry_active:
            for s_num in range(1, DEFAULT_SET_COUNT + 1):
                st = get_effective_set_status_for_college(db, college_id, d.id, s_num)
                set_items.append(
                    {
                        "domain_id": d.id,
                        "domain_name": d.name,
                        "set_number": s_num,
                        **st,
                    }
                )

    history_rows = list(
        db.execute(
            select(AuditLog)
            .where(
                AuditLog.target_college_id == college_id,
                AuditLog.action.in_(_ACCESS_AUDIT_ACTIONS),
            )
            .order_by(AuditLog.created_at.desc(), AuditLog.id.desc())
            .limit(40)
        ).scalars().all()
    )
    history = [
        {
            "id": r.id,
            "action": r.action,
            "actor_email": r.actor_email,
            "target_user_id": r.target_user_id,
            "details_json": r.details_json or {},
            "created_at": r.created_at,
        }
        for r in history_rows
    ]

    return {
        "college_id": college.id,
        "college_name": college.name,
        "college_code": college.college_code,
        "college_status": college.status,
        "domains": domain_items,
        "sets": set_items,
        "history": history,
    }


def set_college_domain_access(
    db: Session,
    *,
    college_id: int,
    domain_id: int,
    is_enabled: bool,
    admin_user: User,
) -> dict[str, Any]:
    college = db.get(College, college_id)
    if not college:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="College not found.")
    domain = db.get(Domain, domain_id)
    if not domain:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Domain not found.")

    registry_active, registry_status = _is_registry_domain_active(domain)
    if is_enabled and not registry_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot enable '{domain.name}' while it is in {registry_status} status.",
        )

    existing = db.execute(
        select(CollegeDomainAccess).where(
            CollegeDomainAccess.college_id == college_id,
            CollegeDomainAccess.domain_id == domain_id,
        )
    ).scalar_one_or_none()
    now = datetime.now(timezone.utc)
    if existing:
        existing.is_enabled = bool(is_enabled)
        existing.updated_by_user_id = admin_user.id
        existing.updated_at = now
        row = existing
    else:
        row = CollegeDomainAccess(
            college_id=college_id,
            domain_id=domain_id,
            is_enabled=bool(is_enabled),
            updated_by_user_id=admin_user.id,
        )
        db.add(row)
        db.flush()

    log_event(
        db,
        action="college_domain_enabled" if is_enabled else "college_domain_disabled",
        actor_user=admin_user,
        target_college_id=college_id,
        details={
            "college_id": college_id,
            "college_name": college.name,
            "domain_id": domain_id,
            "domain_name": domain.name,
            "is_enabled": bool(is_enabled),
        },
    )
    db.refresh(row)
    return {
        "domain_id": domain.id,
        "domain_name": domain.name,
        "description": domain.description,
        "registry_status": registry_status,
        "is_enrollable": registry_active,
        "college_enabled": bool(row.is_enabled),
        "has_override": True,
        "updated_at": row.updated_at,
    }


def update_college_set_release(
    db: Session,
    *,
    college_id: int,
    domain_id: int,
    set_number: int,
    status_val: str,
    scheduled_release_at: datetime | None,
    admin_user: User,
) -> dict[str, Any]:
    college = db.get(College, college_id)
    if not college:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="College not found.")
    domain = db.get(Domain, domain_id)
    if not domain:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Domain not found.")
    if set_number < 1 or set_number > DEFAULT_SET_COUNT:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"set_number must be between 1 and {DEFAULT_SET_COUNT}.",
        )
    if status_val == "scheduled" and scheduled_release_at is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="scheduled_release_at timestamp is required when status is 'scheduled'.",
        )

    now = datetime.now(timezone.utc)
    existing = db.execute(
        select(CollegeLearningSetRelease).where(
            CollegeLearningSetRelease.college_id == college_id,
            CollegeLearningSetRelease.domain_id == domain_id,
            CollegeLearningSetRelease.set_number == set_number,
        )
    ).scalar_one_or_none()
    if existing:
        existing.status = status_val
        existing.scheduled_release_at = scheduled_release_at if status_val == "scheduled" else None
        existing.released_by_user_id = admin_user.id
        existing.released_at = now if status_val == "unlocked" else None
        existing.updated_at = now
        row = existing
    else:
        row = CollegeLearningSetRelease(
            college_id=college_id,
            domain_id=domain_id,
            set_number=set_number,
            status=status_val,
            scheduled_release_at=scheduled_release_at if status_val == "scheduled" else None,
            released_by_user_id=admin_user.id,
            released_at=now if status_val == "unlocked" else None,
        )
        db.add(row)
        db.flush()

    log_event(
        db,
        action=f"college_learning_set_{status_val}",
        actor_user=admin_user,
        target_college_id=college_id,
        details={
            "college_id": college_id,
            "college_name": college.name,
            "domain_id": domain_id,
            "domain_name": domain.name,
            "set_number": set_number,
            "status": status_val,
            "scheduled_release_at": scheduled_release_at.isoformat() if scheduled_release_at else None,
        },
    )
    st = get_effective_set_status_for_college(db, college_id, domain_id, set_number)
    return {
        "domain_id": domain.id,
        "domain_name": domain.name,
        "set_number": set_number,
        **st,
    }


def release_next_set_for_college(
    db: Session,
    *,
    college_id: int,
    domain_id: int,
    admin_user: User,
) -> dict[str, Any]:
    for s_num in range(1, DEFAULT_SET_COUNT + 1):
        st = get_effective_set_status_for_college(db, college_id, domain_id, s_num)
        if not st["effective_unlocked"]:
            return update_college_set_release(
                db=db,
                college_id=college_id,
                domain_id=domain_id,
                set_number=s_num,
                status_val="unlocked",
                scheduled_release_at=None,
                admin_user=admin_user,
            )
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="All learning sets (1 to 4) are already unlocked for this college and domain.",
    )


def get_student_college_access(db: Session, user: User) -> dict[str, Any]:
    college = db.get(College, user.college_id) if user.college_id else None
    domains = list(db.execute(select(Domain).order_by(Domain.id.asc())).scalars().all())
    items: list[dict[str, Any]] = []
    for d in domains:
        registry_active, _ = _is_registry_domain_active(d)
        if not registry_active:
            continue
        enabled, _ = is_domain_enabled_for_college(db, user.college_id, d.id)
        unlocked_sets: list[int] = []
        locked_sets: list[int] = []
        for s_num in range(1, DEFAULT_SET_COUNT + 1):
            ok, _ = is_set_unlocked_for_student(
                db,
                user_id=user.id,
                college_id=user.college_id,
                domain_id=d.id,
                set_number=s_num,
            )
            if ok and enabled:
                unlocked_sets.append(s_num)
            else:
                locked_sets.append(s_num)
        items.append(
            {
                "domain_id": d.id,
                "domain_name": d.name,
                "description": d.description,
                "is_enabled_for_college": enabled,
                "unlocked_sets": unlocked_sets,
                "locked_sets": locked_sets,
            }
        )
    return {
        "college_id": user.college_id,
        "college_name": college.name if college else None,
        "admission_status": getattr(user, "admission_status", ADMISSION_STATUS_APPROVED),
        "domains": items,
    }
