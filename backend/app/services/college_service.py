import secrets
from datetime import datetime, timezone
from fastapi import HTTPException, status
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.models.college import College
from app.models.user import User
from app.schemas.college import CollegeCreate, CollegeAdminCreate, CollegeUpdate
from app.services.auth_service import hash_password, get_user_by_email


def get_college_by_code(db: Session, college_code: str) -> College | None:
    """Finds an active college by its invite code (case-insensitive)."""
    normalized = college_code.strip().upper()
    stmt = select(College).where(
        func.upper(College.college_code) == normalized,
        College.status == "active",
    )
    return db.execute(stmt).scalar_one_or_none()


def get_college_by_id(db: Session, college_id: int) -> College | None:
    """Finds a college by primary key ID."""
    stmt = select(College).where(College.id == college_id)
    return db.execute(stmt).scalar_one_or_none()


def create_college(db: Session, data: CollegeCreate) -> College:
    """Creates a new institution with a unique uppercase college invite code."""
    code = data.college_code.strip().upper()
    existing = db.execute(
        select(College).where(func.upper(College.college_code) == code)
    ).scalar_one_or_none()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"A college with code '{code}' already exists.",
        )

    college = College(
        name=data.name.strip(),
        city=data.city.strip(),
        college_code=code,
        status="active",
    )
    db.add(college)
    db.commit()
    db.refresh(college)
    return college


def list_colleges(db: Session) -> list[dict]:
    """Lists all colleges with counts of enrolled students and assigned admins."""
    colleges = db.execute(select(College).order_by(College.name.asc())).scalars().all()
    results = []
    for c in colleges:
        student_count = db.execute(
            select(func.count(User.id)).where(User.college_id == c.id, User.role == "student")
        ).scalar() or 0
        admin_count = db.execute(
            select(func.count(User.id)).where(User.college_id == c.id, User.role == "college_admin")
        ).scalar() or 0
        results.append({
            "id": c.id,
            "name": c.name,
            "city": c.city,
            "college_code": c.college_code,
            "status": c.status,
            "created_at": c.created_at,
            "student_count": student_count,
            "admin_count": admin_count,
        })
    return results


def create_college_admin(
    db: Session, college_id: int, data: CollegeAdminCreate
) -> tuple[User, str]:
    """Provisions a college administrator account with a one-time temporary password."""
    college = get_college_by_id(db, college_id)
    if not college:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="College not found.",
        )

    email = data.email.lower().strip()
    existing = get_user_by_email(db, email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"User with email '{email}' already exists.",
        )

    # Generate secure 12-char temporary password (e.g. Temp!x8a2Kq9L)
    temp_pass = "Temp!" + secrets.token_urlsafe(8)

    admin_user = User(
        email=email,
        full_name=data.full_name.strip(),
        hashed_password=hash_password(temp_pass),
        role="college_admin",
        college_id=college_id,
        consent_given=True,
        must_change_password=True,
    )
    db.add(admin_user)
    db.commit()
    db.refresh(admin_user)

    return admin_user, temp_pass


def list_college_admins(db: Session, college_id: int) -> list[User]:
    """Returns all administrators assigned to the specified college."""
    stmt = (
        select(User)
        .where(User.college_id == college_id, User.role == "college_admin")
        .order_by(User.full_name.asc())
    )
    return list(db.execute(stmt).scalars().all())


def edit_college(db: Session, college_id: int, data: CollegeUpdate) -> College:
    """Updates name or city of an existing college institution."""
    college = get_college_by_id(db, college_id)
    if not college:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="College not found.")
    if data.name is not None and data.name.strip():
        college.name = data.name.strip()
    if data.city is not None and data.city.strip():
        college.city = data.city.strip()
    db.commit()
    db.refresh(college)
    return college


def toggle_college_status(db: Session, college_id: int, new_status: str) -> College:
    """Activates or deactivates a college institution."""
    college = get_college_by_id(db, college_id)
    if not college:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="College not found.")
    college.status = new_status
    db.commit()
    db.refresh(college)
    return college


def regenerate_college_code(db: Session, college_id: int) -> tuple[College, str]:
    """Regenerates a fresh unique uppercase invite code for a college."""
    college = get_college_by_id(db, college_id)
    if not college:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="College not found.")

    prefix = "".join([part[0] for part in college.name.split() if part][:4]).upper() or "CAMPUS"
    for _ in range(10):
        new_code = f"{prefix}-{secrets.token_hex(3).upper()}"
        existing = db.execute(select(College).where(College.college_code == new_code)).scalar_one_or_none()
        if not existing:
            college.college_code = new_code
            db.commit()
            db.refresh(college)
            return college, new_code

    new_code = f"CODE-{secrets.token_hex(4).upper()}"
    college.college_code = new_code
    db.commit()
    db.refresh(college)
    return college, new_code


def reset_college_admin_password(db: Session, admin_id: int) -> tuple[User, str]:
    """Resets college administrator password, setting must_change_password=True."""
    stmt = select(User).where(User.id == admin_id, User.role == "college_admin")
    admin = db.execute(stmt).scalar_one_or_none()
    if not admin:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="College administrator not found.")

    temp_pass = "Temp!" + secrets.token_urlsafe(8)
    admin.hashed_password = hash_password(temp_pass)
    admin.must_change_password = True
    db.commit()
    db.refresh(admin)
    return admin, temp_pass


def toggle_college_admin_status(db: Session, admin_id: int, is_active: bool) -> User:
    """Activates or deactivates a college administrator account."""
    stmt = select(User).where(User.id == admin_id, User.role == "college_admin")
    admin = db.execute(stmt).scalar_one_or_none()
    if not admin:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="College administrator not found.")
    admin.is_active = is_active
    db.commit()
    db.refresh(admin)
    return admin


def list_colleges_paginated(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    search: str | None = None,
    status_filter: str | None = None,
) -> tuple[list[dict], int]:
    """Returns paginated colleges with student and admin enrollment counts."""
    page = max(1, page)
    page_size = max(1, min(page_size, 100))

    query = select(College)
    if status_filter and status_filter.lower() in ("active", "inactive"):
        query = query.where(College.status == status_filter.lower())
    if search and search.strip():
        term = f"%{search.strip()}%"
        query = query.where(
            (College.name.ilike(term))
            | (College.city.ilike(term))
            | (College.college_code.ilike(term))
        )

    count_stmt = select(func.count()).select_from(query.subquery())
    total = db.execute(count_stmt).scalar() or 0

    colleges = list(
        db.execute(
            query.order_by(College.name.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        ).scalars().all()
    )

    items = []
    for c in colleges:
        student_count = db.execute(
            select(func.count(User.id)).where(User.college_id == c.id, User.role == "student")
        ).scalar() or 0
        admin_count = db.execute(
            select(func.count(User.id)).where(User.college_id == c.id, User.role == "college_admin")
        ).scalar() or 0
        items.append({
            "id": c.id,
            "name": c.name,
            "city": c.city,
            "college_code": c.college_code,
            "status": c.status,
            "created_at": c.created_at,
            "student_count": student_count,
            "admin_count": admin_count,
        })
    return items, total


def list_all_college_admins_paginated(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    college_id: int | None = None,
    search: str | None = None,
) -> tuple[list[dict], int]:
    """Returns paginated college administrators across all or specific colleges."""
    page = max(1, page)
    page_size = max(1, min(page_size, 100))

    query = select(User).where(User.role == "college_admin")
    if college_id:
        query = query.where(User.college_id == college_id)
    if search and search.strip():
        term = f"%{search.strip()}%"
        query = query.where(
            (User.full_name.ilike(term)) | (User.email.ilike(term))
        )

    count_stmt = select(func.count()).select_from(query.subquery())
    total = db.execute(count_stmt).scalar() or 0

    admins = list(
        db.execute(
            query.order_by(User.full_name.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        ).scalars().all()
    )

    items = []
    for a in admins:
        c_name = a.college.name if a.college else None
        items.append({
            "id": a.id,
            "email": a.email,
            "full_name": a.full_name,
            "college_id": a.college_id,
            "college_name": c_name,
            "role": a.role,
            "is_active": a.is_active,
            "must_change_password": a.must_change_password,
            "created_at": a.created_at,
        })
    return items, total


def list_college_students(db: Session, college_id: int) -> list[User]:
    """Returns all students enrolled in the specified college."""
    stmt = (
        select(User)
        .where(User.college_id == college_id, User.role == "student")
        .order_by(User.full_name.asc())
    )
    return list(db.execute(stmt).scalars().all())


def get_college_tpo_analytics(db: Session, college_id: int):
    """Computes comprehensive Placement Readiness Index (PRI), domain breakdowns, starting level distributions, and milestone progression for a college."""
    import json
    from app.models.checkpoint import CheckpointAttempt
    from app.models.cohort import CohortRequest
    from app.models.diagnostic_test import DiagnosticTest
    from app.models.plan import Plan, PlanStep
    from app.models.profile import Profile
    from app.schemas.college import (
        CheckpointFunnelItem,
        CollegeAnalyticsResponse,
        DomainBreakdownItem,
        StartingLevelBreakdownItem,
        StudentPlacementItem,
    )

    college = get_college_by_id(db, college_id)
    if not college:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="College not found.")

    students = list_college_students(db, college_id)
    total_students = len(students)

    domain_counts: dict[str, int] = {}
    level_counts: dict[str, int] = {"beginner": 0, "intermediate": 0, "advanced": 0}
    checkpoint_funnel_counts: dict[int, int] = {}

    student_items: list[StudentPlacementItem] = []
    total_pri_sum = 0.0
    total_progress_sum = 0.0

    campus_ready = 0
    in_progress = 0
    needs_guidance = 0
    profiles_completed = 0
    starting_tests_taken = 0

    for s in students:
        # 1. Profile data
        prof = db.execute(select(Profile).where(Profile.user_id == s.id)).scalar_one_or_none()
        course = prof.course if prof else None
        year = prof.year_of_study if prof else None
        target_role = prof.target_role if prof else "General Engineering"
        duration_months = prof.duration_months if prof and prof.duration_months else 6
        if prof:
            profiles_completed += 1

        # Domain breakdown
        domain_counts[target_role] = domain_counts.get(target_role, 0) + 1

        # 2. Latest Plan & Progress
        plan_stmt = (
            select(Plan)
            .where(Plan.user_id == s.id)
            .order_by(desc(Plan.created_at))
        )
        plan = db.execute(plan_stmt).scalars().first()

        completed_steps = 0
        total_steps = 0
        total_checkpoints = len(plan.checkpoint_schedule) if plan and plan.checkpoint_schedule else 7

        if plan:
            steps = db.execute(select(PlanStep).where(PlanStep.plan_id == plan.id)).scalars().all()
            total_steps = len(steps)
            completed_steps = sum(1 for step in steps if step.is_done)

        roadmap_prog = round((completed_steps / total_steps) * 100, 1) if total_steps > 0 else 0.0
        total_progress_sum += roadmap_prog

        # 3. Diagnostic Score & Starting Level
        diag_stmt = (
            select(DiagnosticTest)
            .where(DiagnosticTest.user_id == s.id, DiagnosticTest.is_completed == True)
            .order_by(desc(DiagnosticTest.completed_at))
        )
        diag = db.execute(diag_stmt).scalars().first()
        diag_score = diag.percentage if diag else None
        if diag_score is not None:
            starting_tests_taken += 1

        starting_level = "beginner"
        if diag and diag.starting_level:
            starting_level = diag.starting_level.lower()
        elif plan and plan.starting_level:
            starting_level = plan.starting_level.lower()
        if starting_level not in level_counts:
            starting_level = "beginner"
        level_counts[starting_level] += 1

        # 4. Checkpoints passed
        chk_stmt = (
            select(CheckpointAttempt)
            .where(CheckpointAttempt.user_id == s.id)
            .order_by(desc(CheckpointAttempt.completed_at))
        )
        chk_attempts = db.execute(chk_stmt).scalars().all()

        passed_indices: set[int] = set()
        passed_scores: list[float] = []
        last_active = s.created_at
        failed_count = 0

        for ca in chk_attempts:
            if ca.passed:
                passed_indices.add(ca.checkpoint_index)
                passed_scores.append(ca.percentage)
                checkpoint_funnel_counts[ca.checkpoint_index] = checkpoint_funnel_counts.get(ca.checkpoint_index, 0) + 1
            else:
                failed_count += 1
            if ca.completed_at and (last_active is None or ca.completed_at > last_active):
                last_active = ca.completed_at

        avg_chk_score = (sum(passed_scores) / len(passed_scores)) if passed_scores else (diag_score or 0.0)
        checkpoints_passed = len(passed_indices)
        latest_chk_score = chk_attempts[0].percentage if chk_attempts else None

        # Determine Student Progress Status: 'on_track', 'behind', 'needs_support'
        if failed_count >= 2:
            status_label = "needs_support"
        elif failed_count == 1 or (roadmap_prog < 20.0 and total_steps > 0):
            status_label = "behind"
        else:
            status_label = "on_track"

        # 5. Placement Readiness Index (PRI) Formula:
        # PRI = 0.35 * progress + 0.35 * avg_chk + 0.20 * diag + 0.10 * milestone_factor
        diag_component = diag_score if diag_score is not None else 40.0
        milestone_factor = min(100.0, checkpoints_passed * 25.0)
        pri = round(
            (0.35 * roadmap_prog)
            + (0.35 * avg_chk_score)
            + (0.20 * diag_component)
            + (0.10 * milestone_factor),
            1,
        )
        total_pri_sum += pri

        if pri >= 70.0:
            tier = "Campus Ready"
            campus_ready += 1
        elif pri >= 40.0:
            tier = "In Progress"
            in_progress += 1
        else:
            tier = "Needs Guidance"
            needs_guidance += 1

        from app.models.curriculum import StudentDayProgress
        days_comp = db.execute(
            select(func.count(StudentDayProgress.id)).where(
                StudentDayProgress.user_id == s.id,
                StudentDayProgress.status == "completed",
            )
        ).scalar() or 0
        curr_wk = (days_comp // 7) + 1
        curr_d = (days_comp % 7) + 1

        plan_created = plan.created_at if plan else None
        if plan_created:
            p_dt = plan_created.replace(tzinfo=timezone.utc) if plan_created.tzinfo is None else plan_created
            elapsed_days = max(1, (datetime.now(timezone.utc) - p_dt).days + 1)
            on_track_stat = "behind" if (elapsed_days - days_comp >= 2) else "on_track"
        else:
            on_track_stat = "on_track"

        student_items.append(
            StudentPlacementItem(
                id=s.id,
                full_name=s.full_name,
                email=s.email,
                course=course,
                year_of_study=year,
                target_role=target_role,
                duration_months=duration_months,
                starting_level=starting_level,
                latest_checkpoint_score=latest_chk_score,
                status=status_label,
                roadmap_progress=roadmap_prog,
                completed_steps=completed_steps,
                total_steps=total_steps,
                diagnostic_score=diag_score,
                checkpoints_passed=checkpoints_passed,
                total_checkpoints=total_checkpoints,
                placement_readiness_index=pri,
                readiness_tier=tier,
                last_active=last_active,
                current_week=curr_wk,
                current_day=curr_d,
                days_completed=days_comp,
                on_track_status=on_track_stat,
            )
        )

    # Sort students descending by PRI score
    student_items.sort(key=lambda x: x.placement_readiness_index, reverse=True)

    # Build domain breakdown list
    domain_breakdown = [
        DomainBreakdownItem(
            domain_name=d_name,
            count=cnt,
            percentage=round((cnt / max(1, total_students)) * 100, 1),
        )
        for d_name, cnt in sorted(domain_counts.items(), key=lambda x: x[1], reverse=True)
    ]

    # Build starting level breakdown list
    level_breakdown = [
        StartingLevelBreakdownItem(
            level=lvl,
            count=level_counts[lvl],
            percentage=round((level_counts[lvl] / max(1, total_students)) * 100, 1),
        )
        for lvl in ["beginner", "intermediate", "advanced"]
    ]

    # Build checkpoint funnel (Milestones 1 to 5)
    checkpoint_funnel = [
        CheckpointFunnelItem(
            checkpoint_index=idx,
            label=f"Day {idx * 20} Checkpoint",
            passed_count=checkpoint_funnel_counts.get(idx, 0),
            pass_rate_percentage=round((checkpoint_funnel_counts.get(idx, 0) / max(1, total_students)) * 100, 1),
        )
        for idx in range(1, 6)
    ]

    # Active cohorts count
    active_cohorts = db.execute(
        select(func.count(CohortRequest.id)).where(
            CohortRequest.college_id == college_id,
            CohortRequest.status.in_(["approved", "active"])
        )
    ).scalar() or 0

    avg_pri = round(total_pri_sum / max(1, total_students), 1)
    avg_prog = round(total_progress_sum / max(1, total_students), 1)

    return CollegeAnalyticsResponse(
        college_id=college.id,
        college_name=college.name,
        college_code=college.college_code,
        total_students=total_students,
        profiles_completed_count=profiles_completed,
        starting_tests_taken_count=starting_tests_taken,
        active_cohorts_count=active_cohorts,
        campus_ready_count=campus_ready,
        in_progress_count=in_progress,
        needs_guidance_count=needs_guidance,
        average_pri=avg_pri,
        average_progress=avg_prog,
        domain_breakdown=domain_breakdown,
        level_breakdown=level_breakdown,
        checkpoint_funnel=checkpoint_funnel,
        students=student_items,
    )


def get_college_weak_concepts(db: Session, college_id: int):
    """Calculates the concepts most students in this college struggle with or fail, per domain."""
    import json
    from app.models.checkpoint import CheckpointAttempt
    from app.models.profile import Profile
    from app.schemas.college import CollegeWeakConceptsResponse, WeakConceptItem

    college = get_college_by_id(db, college_id)
    if not college:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="College not found.")

    students = list_college_students(db, college_id)
    if not students:
        return CollegeWeakConceptsResponse(
            college_id=college.id,
            college_name=college.name,
            weak_concepts=[],
        )

    student_id_to_role = {}
    for s in students:
        prof = db.execute(select(Profile.target_role).where(Profile.user_id == s.id)).scalar_one_or_none()
        student_id_to_role[s.id] = prof or "Web Development"

    student_ids = [s.id for s in students]
    attempts = db.execute(
        select(CheckpointAttempt).where(CheckpointAttempt.user_id.in_(student_ids))
    ).scalars().all()

    # Tally concept failures per domain: (domain_name, concept) -> set of user_ids
    domain_concept_strugglers: dict[tuple[str, str], set[int]] = {}
    domain_student_counts: dict[str, set[int]] = {}

    for s_id, r_name in student_id_to_role.items():
        domain_student_counts.setdefault(r_name, set()).add(s_id)

    for att in attempts:
        r_name = student_id_to_role.get(att.user_id, "Web Development")
        raw_wc = att.weak_concepts
        if isinstance(raw_wc, str):
            try:
                raw_wc = json.loads(raw_wc)
            except Exception:
                raw_wc = []
        if isinstance(raw_wc, list):
            for concept in raw_wc:
                if concept and isinstance(concept, str):
                    key = (r_name, concept.strip())
                    domain_concept_strugglers.setdefault(key, set()).add(att.user_id)

    weak_concept_items: list[WeakConceptItem] = []
    for (d_name, concept), u_set in domain_concept_strugglers.items():
        total_in_domain = len(domain_student_counts.get(d_name, set()))
        struggle_count = len(u_set)
        rate = round((struggle_count / max(1, total_in_domain)) * 100, 1)
        weak_concept_items.append(
            WeakConceptItem(
                domain_name=d_name,
                concept=concept,
                struggling_students_count=struggle_count,
                failure_rate=rate,
            )
        )

    # Sort descending by struggling students count
    weak_concept_items.sort(key=lambda x: (x.struggling_students_count, x.failure_rate), reverse=True)

    return CollegeWeakConceptsResponse(
        college_id=college.id,
        college_name=college.name,
        weak_concepts=weak_concept_items,
    )


def get_enriched_student_detail(db: Session, student_id: int, current_user: User):
    """Returns detailed student profile, full score history, roadmap progress, and notification history with college isolation and audit logging."""
    from app.models.checkpoint import CheckpointAttempt
    from app.models.diagnostic_test import DiagnosticTest
    from app.models.notification import Notification
    from app.models.plan import Plan, PlanStep
    from app.models.profile import Profile
    from app.schemas.college import (
        StudentEnrichedDetailResponse,
        StudentNotificationItem,
        StudentRoadmapProgress,
        StudentScoreHistoryItem,
    )
    from app.services.audit_service import log_event

    student = db.execute(select(User).where(User.id == student_id, User.role == "student")).scalar_one_or_none()
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found.")

    if current_user.role == "college_admin" and student.college_id != current_user.college_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden: you cannot access records belonging to another college.",
        )

    # Audit log entry (who, whose, when)
    log_event(
        db,
        action="student_detail_view",
        actor_user=current_user,
        target_user_id=student.id,
        target_college_id=student.college_id,
        details={
            "student_email": student.email,
            "student_name": student.full_name,
            "viewed_by_role": current_user.role,
        },
    )

    prof = db.execute(select(Profile).where(Profile.user_id == student.id)).scalar_one_or_none()
    plan = db.execute(select(Plan).where(Plan.user_id == student.id).order_by(desc(Plan.created_at))).scalars().first()
    attempts = list(db.execute(select(CheckpointAttempt).where(CheckpointAttempt.user_id == student.id).order_by(desc(CheckpointAttempt.completed_at))).scalars().all())

    # 1. Score history (Diagnostic + Checkpoints) - Rule 5: never leaks question answer keys!
    score_history: list[StudentScoreHistoryItem] = []
    diag = db.execute(select(DiagnosticTest).where(DiagnosticTest.user_id == student.id, DiagnosticTest.is_completed == True).order_by(desc(DiagnosticTest.completed_at))).scalars().first()
    if diag:
        score_history.append(
            StudentScoreHistoryItem(
                assessment_type="diagnostic",
                title="Diagnostic Baseline Assessment",
                score=diag.score,
                total_questions=diag.total_questions,
                percentage=diag.percentage,
                passed=True,
                completed_at=diag.completed_at,
            )
        )

    for ca in attempts:
        score_history.append(
            StudentScoreHistoryItem(
                assessment_type="checkpoint",
                title=f"Day {ca.checkpoint_index * 20} Checkpoint ({ca.phase_name})",
                score=ca.score,
                total_questions=ca.total_questions,
                percentage=ca.percentage,
                passed=ca.passed,
                completed_at=ca.completed_at,
            )
        )

    # 2. Roadmap progress
    roadmap_prog: StudentRoadmapProgress | None = None
    if plan:
        steps = db.execute(select(PlanStep).where(PlanStep.plan_id == plan.id)).scalars().all()
        completed_steps = sum(1 for s in steps if s.is_done)
        total_steps = len(steps)
        progress_pct = round((completed_steps / total_steps) * 100, 1) if total_steps > 0 else 0.0
        roadmap_prog = StudentRoadmapProgress(
            plan_id=plan.id,
            target_role=plan.target_role,
            completed_steps=completed_steps,
            total_steps=total_steps,
            progress_percentage=progress_pct,
        )

    # 3. Notification history
    notifications = db.execute(
        select(Notification)
        .where(Notification.user_id == student.id)
        .order_by(desc(Notification.created_at))
        .limit(20)
    ).scalars().all()

    notification_history = [
        StudentNotificationItem(
            id=n.id,
            title=n.title,
            message=n.message,
            type=n.type,
            created_at=n.created_at,
        )
        for n in notifications
    ]

    failed_count = sum(1 for ca in attempts if not ca.passed)
    if failed_count >= 2:
        status_label = "needs_support"
    elif failed_count == 1 or (roadmap_prog and roadmap_prog.progress_percentage < 20.0 and roadmap_prog.total_steps > 0):
        status_label = "behind"
    else:
        status_label = "on_track"

    latest_score = attempts[0].percentage if attempts else None

    plans_count = db.execute(select(func.count(Plan.id)).where(Plan.user_id == student.id)).scalar() or 0
    checkpoint_attempts_count = len(attempts)
    recent_attempts_dicts = [
        {
            "checkpoint_index": ca.checkpoint_index,
            "phase_name": ca.phase_name,
            "score": ca.score,
            "total_questions": ca.total_questions,
            "percentage": ca.percentage,
            "passed": ca.passed,
            "completed_at": ca.completed_at,
        }
        for ca in attempts
    ]

    return StudentEnrichedDetailResponse(
        student={
            "id": student.id,
            "email": student.email,
            "full_name": student.full_name,
            "college_id": student.college_id,
            "college_name": student.college.name if student.college else None,
            "created_at": student.created_at,
        },
        profile={
            "target_role": prof.target_role if prof else None,
            "duration_months": prof.duration_months if prof else 6,
            "starting_level": (diag.starting_level.lower() if diag and diag.starting_level else (plan.starting_level.lower() if plan and plan.starting_level else "beginner")),
            "course": prof.course if prof else None,
            "year_of_study": prof.year_of_study if prof else None,
            "hours_per_week": prof.hours_per_week if prof else None,
        } if prof else None,
        status=status_label,
        latest_checkpoint_score=latest_score,
        score_history=score_history,
        roadmap_progress=roadmap_prog,
        notification_history=notification_history,
        recent_checkpoint_attempts=recent_attempts_dicts,
        plans_count=plans_count,
        checkpoint_attempts_count=checkpoint_attempts_count,
    )


def generate_college_students_csv(db: Session, college_id: int, actor_user: User) -> str:
    """Generates a CSV export of enrolled students for a college and logs an audit entry."""
    import csv
    import io
    from app.services.audit_service import log_event

    if actor_user.role == "college_admin" and actor_user.college_id != college_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden: you cannot export records belonging to another college.",
        )

    college = get_college_by_id(db, college_id)
    if not college:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="College not found.")

    # Audit export event
    log_event(
        db,
        action="export_college_students_csv",
        actor_user=actor_user,
        target_college_id=college_id,
        details={
            "college_name": college.name,
            "college_code": college.college_code,
            "exported_by_role": actor_user.role,
        },
    )

    analytics = get_college_tpo_analytics(db, college_id)

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Student ID",
        "Full Name",
        "Email Address",
        "Course",
        "Year of Study",
        "Target Domain",
        "Duration (Months)",
        "Starting Level",
        "Latest Checkpoint Score (%)",
        "Checkpoints Passed",
        "Total Checkpoints",
        "Curriculum Progress (%)",
        "Placement Readiness Index (PRI)",
        "Readiness Tier",
        "Progress Status",
        "Last Active Date",
    ])

    for s in analytics.students:
        writer.writerow([
            s.id,
            s.full_name,
            s.email,
            s.course or "N/A",
            s.year_of_study or "N/A",
            s.target_role or "Unspecified",
            s.duration_months or 6,
            s.starting_level or "beginner",
            s.latest_checkpoint_score if s.latest_checkpoint_score is not None else "Not Attempted",
            s.checkpoints_passed,
            s.total_checkpoints,
            s.roadmap_progress,
            s.placement_readiness_index,
            s.readiness_tier,
            s.status.replace("_", " ").title(),
            s.last_active.strftime("%Y-%m-%d %H:%M") if s.last_active else "N/A",
        ])

    return output.getvalue()


def generate_all_colleges_students_csv(db: Session, actor_user: User) -> str:
    """Generates a cross-college CSV export for Head Administrators and logs an audit entry."""
    import csv
    import io
    from app.services.audit_service import log_event

    if actor_user.role != "head_admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden: only head administrators can export cross-college records.",
        )

    log_event(
        db,
        action="export_all_colleges_students_csv",
        actor_user=actor_user,
        details={"exported_by": actor_user.email},
    )

    colleges = db.execute(select(College).order_by(College.name.asc())).scalars().all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "College Name",
        "College Code",
        "City",
        "Student ID",
        "Full Name",
        "Email Address",
        "Course",
        "Year of Study",
        "Target Domain",
        "Duration (Months)",
        "Starting Level",
        "Latest Checkpoint Score (%)",
        "Checkpoints Passed",
        "Total Checkpoints",
        "Curriculum Progress (%)",
        "Placement Readiness Index (PRI)",
        "Readiness Tier",
        "Progress Status",
        "Last Active Date",
    ])

    for col in colleges:
        analytics = get_college_tpo_analytics(db, col.id)
        for s in analytics.students:
            writer.writerow([
                col.name,
                col.college_code,
                col.city,
                s.id,
                s.full_name,
                s.email,
                s.course or "N/A",
                s.year_of_study or "N/A",
                s.target_role or "Unspecified",
                s.duration_months or 6,
                s.starting_level or "beginner",
                s.latest_checkpoint_score if s.latest_checkpoint_score is not None else "Not Attempted",
                s.checkpoints_passed,
                s.total_checkpoints,
                s.roadmap_progress,
                s.placement_readiness_index,
                s.readiness_tier,
                s.status.replace("_", " ").title(),
                s.last_active.strftime("%Y-%m-%d %H:%M") if s.last_active else "N/A",
            ])

    return output.getvalue()


def get_head_admin_overview(db: Session):
    """Provides a bird's eye view of all colleges, active cohorts, average performance scores, and pending launch requests."""
    from app.models.checkpoint import CheckpointAttempt
    from app.models.cohort import CohortRequest
    from app.models.diagnostic_test import DiagnosticTest
    from app.schemas.college import HeadAdminOverviewCollegeItem, HeadAdminOverviewResponse

    colleges = db.execute(select(College).order_by(College.name.asc())).scalars().all()
    college_items: list[HeadAdminOverviewCollegeItem] = []

    total_all_students = 0
    total_all_active_cohorts = 0
    total_all_pending_requests = 0

    for col in colleges:
        students = list_college_students(db, col.id)
        st_count = len(students)
        total_all_students += st_count

        active_cohorts = db.execute(
            select(func.count(CohortRequest.id)).where(
                CohortRequest.college_id == col.id,
                CohortRequest.status.in_(["approved", "active"])
            )
        ).scalar() or 0
        total_all_active_cohorts += active_cohorts

        pending_requests = db.execute(
            select(func.count(CohortRequest.id)).where(
                CohortRequest.college_id == col.id,
                CohortRequest.status == "requested"
            )
        ).scalar() or 0
        total_all_pending_requests += pending_requests

        # Average score across diagnostic & checkpoints
        scores: list[float] = []
        if students:
            st_ids = [s.id for s in students]
            diag_scores = db.execute(
                select(DiagnosticTest.percentage).where(
                    DiagnosticTest.user_id.in_(st_ids),
                    DiagnosticTest.is_completed == True,
                )
            ).scalars().all()
            scores.extend(diag_scores)

            chk_scores = db.execute(
                select(CheckpointAttempt.percentage).where(
                    CheckpointAttempt.user_id.in_(st_ids)
                )
            ).scalars().all()
            scores.extend(chk_scores)

        avg_score = round(sum(scores) / len(scores), 1) if scores else 0.0

        college_items.append(
            HeadAdminOverviewCollegeItem(
                id=col.id,
                name=col.name,
                city=col.city,
                college_code=col.college_code,
                status=col.status,
                student_count=st_count,
                active_cohorts_count=active_cohorts,
                average_score=avg_score,
                pending_requests_count=pending_requests,
            )
        )

    return HeadAdminOverviewResponse(
        total_colleges=len(colleges),
        total_students=total_all_students,
        total_active_cohorts=total_all_active_cohorts,
        total_pending_requests=total_all_pending_requests,
        colleges=college_items,
    )


def get_head_admin_system_health(db: Session):
    """Gathers question bank health, active test sets, AI plan telemetry, pending requests, and recent audit logs."""
    from app.models.audit_log import AuditLog
    from app.models.cohort import CohortRequest
    from app.models.domain import Domain
    from app.models.plan import Plan
    from app.models.question import Question, TestSet
    from app.schemas.college import (
        AITelemetryHealth,
        AuditLogResponse,
        HeadAdminHealthResponse,
        QuestionBankHealthItem,
    )

    pending_requests_count = db.execute(
        select(func.count(CohortRequest.id)).where(CohortRequest.status == "requested")
    ).scalar() or 0

    domains = db.execute(select(Domain).order_by(Domain.name.asc())).scalars().all()
    qb_health: list[QuestionBankHealthItem] = []

    for d in domains:
        beg_cnt = db.execute(
            select(func.count(Question.id)).where(
                Question.domain_id == d.id,
                Question.status == "approved",
                Question.difficulty == "beginner",
            )
        ).scalar() or 0
        int_cnt = db.execute(
            select(func.count(Question.id)).where(
                Question.domain_id == d.id,
                Question.status == "approved",
                Question.difficulty == "intermediate",
            )
        ).scalar() or 0
        adv_cnt = db.execute(
            select(func.count(Question.id)).where(
                Question.domain_id == d.id,
                Question.status == "approved",
                Question.difficulty == "advanced",
            )
        ).scalar() or 0
        tot_appr = beg_cnt + int_cnt + adv_cnt

        active_ts = db.execute(
            select(func.count(TestSet.id)).where(
                TestSet.domain_id == d.id,
                TestSet.status == "active",
            )
        ).scalar() or 0

        qb_health.append(
            QuestionBankHealthItem(
                domain_id=d.id,
                domain_name=d.name,
                beginner_count=beg_cnt,
                intermediate_count=int_cnt,
                advanced_count=adv_cnt,
                total_approved=tot_appr,
                active_test_sets_count=active_ts,
            )
        )

    # AI Telemetry (Zero PII - counts and rate only)
    total_plans = db.execute(select(func.count(Plan.id))).scalar() or 0
    gemini_plans = db.execute(select(func.count(Plan.id)).where(Plan.source == "gemini")).scalar() or 0
    fallback_plans = db.execute(select(func.count(Plan.id)).where(Plan.source == "template")).scalar() or 0
    fallback_pct = round((fallback_plans / max(1, total_plans)) * 100, 1)

    ai_health = AITelemetryHealth(
        total_plans_generated=total_plans,
        gemini_generated_count=gemini_plans,
        template_fallback_count=fallback_plans,
        fallback_percentage=fallback_pct,
    )

    # Recent Audit Logs
    recent_logs = db.execute(
        select(AuditLog).order_by(desc(AuditLog.created_at)).limit(10)
    ).scalars().all()

    audit_responses = [
        AuditLogResponse(
            id=l.id,
            actor_user_id=l.actor_user_id,
            actor_email=l.actor_email,
            actor_role=l.actor_role,
            action=l.action,
            target_user_id=l.target_user_id,
            target_college_id=l.target_college_id,
            details_json=l.details_json,
            created_at=l.created_at,
        )
        for l in recent_logs
    ]

    return HeadAdminHealthResponse(
        pending_requests_count=pending_requests_count,
        question_bank_health=qb_health,
        ai_telemetry=ai_health,
        recent_audit_logs=audit_responses,
    )


def get_college_program_settings(db: Session, college_id: int) -> list[dict]:
    """Retrieves multi-semester curriculum settings for all programs (BCA, MCA) for a college.
    If custom settings do not exist, returns program defaults.
    """
    college = get_college_by_id(db, college_id)
    if not college:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="College not found.",
        )

    from app.models.curriculum_engine import CollegeProgramSetting, Program

    programs = db.execute(select(Program).order_by(Program.code)).scalars().all()
    results = []

    for prog in programs:
        setting = db.execute(
            select(CollegeProgramSetting).where(
                CollegeProgramSetting.college_id == college_id,
                CollegeProgramSetting.program_id == prog.id,
            )
        ).scalar_one_or_none()

        if setting:
            results.append({
                "id": setting.id,
                "college_id": setting.college_id,
                "program_id": prog.id,
                "program_code": prog.code,
                "program_name": prog.name,
                "total_years": prog.total_years,
                "years_to_sets": setting.years_to_sets,
                "tiers_by_year": setting.tiers_by_year,
                "created_at": setting.created_at,
                "updated_at": setting.updated_at,
            })
        else:
            if prog.code == "BCA":
                def_years = {"1": 4, "2": 3, "3": 2}
                def_tiers = {
                    "1": ["essential", "standard", "deep"],
                    "2": ["essential", "standard"],
                    "3": ["essential"],
                }
            else:
                def_years = {"1": 3, "2": 2}
                def_tiers = {
                    "1": ["essential", "standard"],
                    "2": ["essential"],
                }

            results.append({
                "id": None,
                "college_id": college_id,
                "program_id": prog.id,
                "program_code": prog.code,
                "program_name": prog.name,
                "total_years": prog.total_years,
                "years_to_sets": def_years,
                "tiers_by_year": def_tiers,
                "created_at": None,
                "updated_at": None,
            })

    return results


def update_college_program_settings(
    db: Session,
    college_id: int,
    program_code: str,
    years_to_sets: dict[str, int],
    tiers_by_year: dict[str, list[str]],
) -> dict:
    """Upserts multi-semester settings for a specific college and program (BCA or MCA).
    Validates total years, non-empty sets (1..6), and allowed tiers.
    """
    college = get_college_by_id(db, college_id)
    if not college:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="College not found.",
        )

    p_code = program_code.strip().upper()
    from app.models.curriculum_engine import CollegeProgramSetting, Program

    program = db.execute(
        select(Program).where(Program.code == p_code)
    ).scalar_one_or_none()

    if not program:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Program '{program_code}' is not supported. Supported programs: BCA, MCA.",
        )

    expected_years = [str(y) for y in range(1, program.total_years + 1)]
    for y in expected_years:
        if y not in years_to_sets:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Missing set count for Year {y}. Program {p_code} requires configurations for years {expected_years}.",
            )
        set_cnt = years_to_sets[y]
        if not isinstance(set_cnt, int) or set_cnt < 1 or set_cnt > 6:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid set count for Year {y}: must be between 1 and 6 sets.",
            )

        if y not in tiers_by_year or not isinstance(tiers_by_year[y], list) or len(tiers_by_year[y]) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Missing tier allocation for Year {y}. Must include at least one tier.",
            )

        valid_tiers = {"essential", "standard", "deep", "core", "extended", "advanced"}
        for t in tiers_by_year[y]:
            if str(t).lower() not in valid_tiers:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid tier '{t}' for Year {y}. Allowed: essential, standard, deep.",
                )

    setting = db.execute(
        select(CollegeProgramSetting).where(
            CollegeProgramSetting.college_id == college_id,
            CollegeProgramSetting.program_id == program.id,
        )
    ).scalar_one_or_none()

    now = datetime.now(timezone.utc)
    if not setting:
        setting = CollegeProgramSetting(
            college_id=college_id,
            program_id=program.id,
            years_to_sets=years_to_sets,
            tiers_by_year=tiers_by_year,
            created_at=now,
            updated_at=now,
        )
        db.add(setting)
    else:
        setting.years_to_sets = years_to_sets
        setting.tiers_by_year = tiers_by_year
        setting.updated_at = now

    db.commit()
    db.refresh(setting)

    return {
        "id": setting.id,
        "college_id": setting.college_id,
        "program_id": program.id,
        "program_code": program.code,
        "program_name": program.name,
        "total_years": program.total_years,
        "years_to_sets": setting.years_to_sets,
        "tiers_by_year": setting.tiers_by_year,
        "created_at": setting.created_at,
        "updated_at": setting.updated_at,
    }


