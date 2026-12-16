"""Understanding-First Performance & Ranking Service.

Reuses OpportunityAI's authoritative Composite Understanding Index (CUI) model
and weights from `app.services.understanding_service`:
  - Transfer Problem Solving: 35%
  - Fault Localization & Debugging: 25%
  - Predictive Code Tracing: 20%
  - Spaced Retention Verification: 20%

Never fabricates missing evidence or treats lesson completion as mastery.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.admission import ADMISSION_STATUS_APPROVED
from app.models.checkpoint import CheckpointAttempt
from app.models.college import College
from app.models.curriculum import (
    Concept,
    CurriculumDay,
    CurriculumWeek,
    StudentConceptProgress,
    StudentDayProgress,
)
from app.models.diagnostic_test import DiagnosticTest
from app.models.domain import Domain
from app.models.plan import Plan
from app.models.profile import Profile
from app.models.understanding import ConceptUnderstandingRecord
from app.models.user import User
from app.services.audit_service import log_event
from app.services.understanding_service import (
    WEIGHT_DEBUG,
    WEIGHT_PREDICTION,
    WEIGHT_RETENTION,
    WEIGHT_TRANSFER,
)

METHODOLOGY_INFO = {
    "principle": "Understanding over content completion (authoritative CUI evidence vectors).",
    "cui_weights": {
        "transfer": WEIGHT_TRANSFER,
        "debug": WEIGHT_DEBUG,
        "prediction": WEIGHT_PREDICTION,
        "retention": WEIGHT_RETENTION,
    },
    "provisional_policy": (
        "ESTABLISHED requires verified CUI with retention/verified mastery; "
        "PROVISIONAL indicates CUI evidence without spaced retention mastery yet; "
        "INSUFFICIENT_EVIDENCE indicates zero evaluated CUI records regardless of lessons completed."
    ),
    "tie_breaking": (
        "Sorted by Evidence Tier (ESTABLISHED > PROVISIONAL > INSUFFICIENT_EVIDENCE), "
        "Average CUI descending, Verified Mastered concepts descending, Evaluated concepts count descending, "
        "Assessment score descending, and Curriculum progress descending. Exact CUI/evidence ties share rank."
    ),
}


def _avg_non_null(values: list[float | None]) -> float | None:
    present = [float(v) for v in values if v is not None]
    if not present:
        return None
    return round(sum(present) / len(present), 4)


def _compute_student_metrics(
    db: Session,
    *,
    students: list[User],
    domain_id: int | None = None,
    colleges_map: dict[int, College] | None = None,
    domains_map: dict[int, Domain] | None = None,
) -> list[dict[str, Any]]:
    if not students:
        return []

    student_ids = [s.id for s in students]
    if colleges_map is None:
        cids = {s.college_id for s in students if s.college_id is not None}
        colleges_map = {
            c.id: c
            for c in db.execute(select(College).where(College.id.in_(cids))).scalars().all()
        } if cids else {}
    if domains_map is None:
        domains_map = {
            d.id: d for d in db.execute(select(Domain).order_by(Domain.id.asc())).scalars().all()
        }

    # Profiles
    profiles_by_uid = {
        p.user_id: p
        for p in db.execute(select(Profile).where(Profile.user_id.in_(student_ids))).scalars().all()
    }

    # Concept -> domain_id mapping for concepts referenced in understanding or progress
    cui_stmt = (
        select(ConceptUnderstandingRecord, CurriculumWeek.domain_id)
        .join(Concept, ConceptUnderstandingRecord.concept_id == Concept.id)
        .join(CurriculumDay, Concept.day_id == CurriculumDay.id)
        .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
        .where(ConceptUnderstandingRecord.user_id.in_(student_ids))
    )
    if domain_id is not None:
        cui_stmt = cui_stmt.where(CurriculumWeek.domain_id == domain_id)

    cui_by_uid: dict[int, list[ConceptUnderstandingRecord]] = defaultdict(list)
    for rec, _rec_domain_id in db.execute(cui_stmt).all():
        cui_by_uid[rec.user_id].append(rec)

    # Concept progress (completion indicator)
    cp_stmt = (
        select(StudentConceptProgress.user_id, func.count(StudentConceptProgress.id))
        .join(Concept, StudentConceptProgress.concept_id == Concept.id)
        .join(CurriculumDay, Concept.day_id == CurriculumDay.id)
        .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
        .where(
            StudentConceptProgress.user_id.in_(student_ids),
            StudentConceptProgress.status == "completed",
        )
    )
    if domain_id is not None:
        cp_stmt = cp_stmt.where(CurriculumWeek.domain_id == domain_id)
    cp_stmt = cp_stmt.group_by(StudentConceptProgress.user_id)
    completed_concepts_map = {uid: int(cnt) for uid, cnt in db.execute(cp_stmt).all()}

    # Day progress
    dp_stmt = (
        select(StudentDayProgress.user_id, func.count(StudentDayProgress.id))
        .join(CurriculumDay, StudentDayProgress.day_id == CurriculumDay.id)
        .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
        .where(
            StudentDayProgress.user_id.in_(student_ids),
            StudentDayProgress.status == "completed",
        )
    )
    if domain_id is not None:
        dp_stmt = dp_stmt.where(CurriculumWeek.domain_id == domain_id)
    dp_stmt = dp_stmt.group_by(StudentDayProgress.user_id)
    completed_days_map = {uid: int(cnt) for uid, cnt in db.execute(dp_stmt).all()}

    # Total published days baseline for percentage denominator in scope
    total_days_stmt = (
        select(func.count(CurriculumDay.id))
        .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
        .where(CurriculumWeek.status == "published", CurriculumDay.status == "published")
    )
    if domain_id is not None:
        total_days_stmt = total_days_stmt.where(CurriculumWeek.domain_id == domain_id)
        scoped_total_days = int(db.execute(total_days_stmt).scalar() or 0)
    else:
        scoped_total_days = 182  # standard 26w * 7d single-track benchmark

    # Diagnostic tests (latest completed in scope)
    diag_stmt = (
        select(DiagnosticTest)
        .where(
            DiagnosticTest.user_id.in_(student_ids),
            DiagnosticTest.is_completed == True,  # noqa: E712
        )
        .order_by(DiagnosticTest.completed_at.desc(), DiagnosticTest.id.desc())
    )
    if domain_id is not None:
        diag_stmt = diag_stmt.where(DiagnosticTest.domain_id == domain_id)
    diag_by_uid: dict[int, float] = {}
    for dt in db.execute(diag_stmt).scalars().all():
        if dt.user_id not in diag_by_uid and dt.percentage is not None:
            diag_by_uid[dt.user_id] = round(float(dt.percentage), 1)

    # Checkpoint attempts (scoped by Plan -> Profile/target domain name when domain_id specified)
    ckpt_stmt = (
        select(Plan.user_id, Plan.target_role, CheckpointAttempt.score)
        .join(Plan, CheckpointAttempt.plan_id == Plan.id)
        .where(Plan.user_id.in_(student_ids), CheckpointAttempt.score.isnot(None))
    )
    if domain_id is not None and domain_id in domains_map:
        d_name = domains_map[domain_id].name
        ckpt_stmt = ckpt_stmt.where(Plan.target_role == d_name)
    ckpt_scores_by_uid: dict[int, list[float]] = defaultdict(list)
    for uid, _role, score in db.execute(ckpt_stmt).all():
        ckpt_scores_by_uid[uid].append(float(score))

    target_domain_name = (
        domains_map[domain_id].name if domain_id is not None and domain_id in domains_map else "All Domains"
    )

    rows: list[dict[str, Any]] = []
    for stu in students:
        prof = profiles_by_uid.get(stu.id)
        stu_domain_id = domain_id if domain_id is not None else (prof.domain_id if prof else None)
        stu_domain_name = (
            domains_map[stu_domain_id].name
            if stu_domain_id is not None and stu_domain_id in domains_map
            else (prof.target_role if prof else None)
        )

        # When filtering to a specific domain, include students enrolled in that domain OR having evidence/diagnostic in it
        recs = cui_by_uid.get(stu.id, [])
        done_days = completed_days_map.get(stu.id, 0)
        done_concepts = completed_concepts_map.get(stu.id, 0)
        diag_score = diag_by_uid.get(stu.id)
        ckpt_avg = (
            round(sum(ckpt_scores_by_uid[stu.id]) / len(ckpt_scores_by_uid[stu.id]), 1)
            if ckpt_scores_by_uid.get(stu.id)
            else None
        )

        if domain_id is not None:
            matches_profile = bool(prof and prof.domain_id == domain_id)
            has_domain_activity = bool(recs or done_days or done_concepts or diag_score is not None or ckpt_avg is not None)
            if not matches_profile and not has_domain_activity:
                continue

        evaluated = [r for r in recs if r.cui is not None]
        avg_cui = _avg_non_null([r.cui for r in evaluated])
        transfer_avg = _avg_non_null([r.transfer_score for r in recs])
        debug_avg = _avg_non_null([r.debug_score for r in recs])
        prediction_avg = _avg_non_null([r.prediction_score for r in recs])
        retention_avg = _avg_non_null([r.retention_score for r in recs])

        verified_mastered_count = sum(1 for r in recs if r.mastery_status == "VERIFIED_MASTERED")
        provisional_competent_count = sum(1 for r in recs if r.mastery_status == "PROVISIONAL_COMPETENT")
        struggling_count = sum(1 for r in recs if r.mastery_status == "STRUGGLING")

        if len(evaluated) == 0 or avg_cui is None:
            evidence_status = "INSUFFICIENT_EVIDENCE"
            is_provisional = True
        elif verified_mastered_count >= 1 or retention_avg is not None:
            evidence_status = "ESTABLISHED"
            is_provisional = False
        else:
            evidence_status = "PROVISIONAL"
            is_provisional = True

        denom = scoped_total_days if scoped_total_days > 0 else 182
        progress_pct = round(min(100.0, (done_days / denom) * 100.0), 1)

        col = colleges_map.get(stu.college_id) if stu.college_id else None
        rows.append(
            {
                "user_id": stu.id,
                "full_name": stu.full_name,
                "university_registration_number": getattr(stu, "university_registration_number", None),
                "college_id": int(stu.college_id or 0),
                "college_name": col.name if col else "Unassigned",
                "domain_id": stu_domain_id,
                "domain_name": stu_domain_name,
                "evidence_status": evidence_status,
                "is_provisional": is_provisional,
                "avg_cui": avg_cui,
                "cui_percentage": round(avg_cui * 100.0, 1) if avg_cui is not None else None,
                "transfer_avg": transfer_avg,
                "debug_avg": debug_avg,
                "prediction_avg": prediction_avg,
                "retention_avg": retention_avg,
                "evaluated_concepts_count": len(evaluated),
                "verified_mastered_count": verified_mastered_count,
                "provisional_competent_count": provisional_competent_count,
                "struggling_count": struggling_count,
                "diagnostic_score": diag_score,
                "checkpoint_avg_score": ckpt_avg,
                "completed_days_count": done_days,
                "completed_concepts_count": done_concepts,
                "progress_percentage": progress_pct,
                "assessment_scope": target_domain_name,
            }
        )

    return rows


def _tier_priority(evidence_status: str) -> int:
    if evidence_status == "ESTABLISHED":
        return 0
    if evidence_status == "PROVISIONAL":
        return 1
    return 2


def _primary_tie_key(row: dict[str, Any]) -> tuple:
    return (
        _tier_priority(row["evidence_status"]),
        -(row["avg_cui"] if row["avg_cui"] is not None else -1.0),
        -int(row["verified_mastered_count"]),
        -int(row["evaluated_concepts_count"]),
    )


def _sort_and_assign_ranks(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows.sort(
        key=lambda r: (
            _tier_priority(r["evidence_status"]),
            -(r["avg_cui"] if r["avg_cui"] is not None else -1.0),
            -int(r["verified_mastered_count"]),
            -int(r["evaluated_concepts_count"]),
            -(r["checkpoint_avg_score"] if r["checkpoint_avg_score"] is not None else -1.0),
            -(r["diagnostic_score"] if r["diagnostic_score"] is not None else -1.0),
            -float(r["progress_percentage"]),
            int(r["user_id"]),
        )
    )

    key_counts: dict[tuple, int] = defaultdict(int)
    for r in rows:
        key_counts[_primary_tie_key(r)] += 1

    prev_key = None
    current_rank = 0
    for idx, r in enumerate(rows, start=1):
        k = _primary_tie_key(r)
        if k != prev_key:
            current_rank = idx
            prev_key = k
        r["rank"] = current_rank
        r["is_tied"] = key_counts[k] > 1

    return rows


def get_college_student_rankings(
    db: Session,
    *,
    actor_user: User,
    requested_college_id: int | None = None,
    domain_id: int | None = None,
    search: str | None = None,
) -> dict[str, Any]:
    """College Admin scoped rankings: strictly restricted to actor_user.college_id."""
    if actor_user.role == "college_admin":
        if not actor_user.college_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="College administrator account is not assigned to a college.",
            )
        if requested_college_id is not None and requested_college_id != actor_user.college_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access forbidden: College Administrators may only view rankings for their assigned college.",
            )
        target_college_id = actor_user.college_id
    elif actor_user.role == "head_admin":
        if requested_college_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="college_id is required.",
            )
        target_college_id = requested_college_id
    else:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions.")

    college = db.get(College, target_college_id)
    if not college:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="College not found.")

    domain_obj = None
    if domain_id is not None:
        domain_obj = db.get(Domain, domain_id)
        if not domain_obj:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Domain not found.")

    students_stmt = select(User).where(
        User.role == "student",
        User.college_id == target_college_id,
        User.admission_status == ADMISSION_STATUS_APPROVED,
        User.is_active == True,  # noqa: E712
    )
    if search and search.strip():
        term = f"%{search.strip()}%"
        students_stmt = students_stmt.where(
            (User.full_name.ilike(term))
            | (User.university_registration_number.ilike(term))
        )

    students = list(db.execute(students_stmt.order_by(User.id.asc())).scalars().all())
    rows = _compute_student_metrics(
        db,
        students=students,
        domain_id=domain_id,
        colleges_map={college.id: college},
    )
    ranked = _sort_and_assign_ranks(rows)

    log_event(
        db,
        action="college_rankings_viewed",
        actor_user=actor_user,
        target_college_id=college.id,
        details={
            "scope": "college",
            "college_id": college.id,
            "domain_id": domain_id,
            "returned_count": len(ranked),
        },
    )

    return {
        "scope": "college",
        "college_id": college.id,
        "college_name": college.name,
        "domain_id": domain_id,
        "domain_name": domain_obj.name if domain_obj else "All Domains",
        "total_students": len(ranked),
        "evidenced_students": sum(1 for r in ranked if r["evidence_status"] == "ESTABLISHED"),
        "provisional_students": sum(1 for r in ranked if r["evidence_status"] == "PROVISIONAL"),
        "insufficient_evidence_students": sum(1 for r in ranked if r["evidence_status"] == "INSUFFICIENT_EVIDENCE"),
        "methodology": METHODOLOGY_INFO,
        "rankings": ranked,
    }


def get_head_admin_rankings(
    db: Session,
    *,
    actor_user: User,
    college_id: int | None = None,
    domain_id: int | None = None,
    search: str | None = None,
) -> dict[str, Any]:
    """Head Admin cross-college & domain comparison rankings."""
    if actor_user.role != "head_admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access restricted to Head Administrators.",
        )

    domain_obj = None
    if domain_id is not None:
        domain_obj = db.get(Domain, domain_id)
        if not domain_obj:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Domain not found.")

    if college_id is not None and not db.get(College, college_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="College not found.")

    colleges = list(
        db.execute(
            select(College).where(College.id == college_id) if college_id is not None else select(College)
        ).scalars().all()
    )
    colleges_map = {c.id: c for c in colleges}

    students_stmt = select(User).where(
        User.role == "student",
        User.admission_status == ADMISSION_STATUS_APPROVED,
        User.is_active == True,  # noqa: E712
        User.college_id.isnot(None),
    )
    if college_id is not None:
        students_stmt = students_stmt.where(User.college_id == college_id)
    if search and search.strip():
        term = f"%{search.strip()}%"
        students_stmt = students_stmt.where(
            (User.full_name.ilike(term))
            | (User.university_registration_number.ilike(term))
        )

    students = list(db.execute(students_stmt.order_by(User.id.asc())).scalars().all())
    rows = _compute_student_metrics(
        db,
        students=students,
        domain_id=domain_id,
        colleges_map=colleges_map,
    )
    ranked_students = _sort_and_assign_ranks(rows)

    rows_by_cid: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for r in ranked_students:
        rows_by_cid[r["college_id"]].append(r)

    comparisons: list[dict[str, Any]] = []
    for c in colleges:
        c_rows = rows_by_cid.get(c.id, [])
        evidenced = [r for r in c_rows if r["avg_cui"] is not None]
        avg_cui = _avg_non_null([r["avg_cui"] for r in evidenced])
        diag_avg = _avg_non_null([r["diagnostic_score"] for r in c_rows])
        avg_prog = round(sum(r["progress_percentage"] for r in c_rows) / len(c_rows), 1) if c_rows else 0.0
        comparisons.append(
            {
                "college_id": c.id,
                "college_name": c.name,
                "college_code": c.college_code,
                "approved_students_count": len(c_rows),
                "evidenced_students_count": len(evidenced),
                "insufficient_evidence_students_count": sum(
                    1 for r in c_rows if r["evidence_status"] == "INSUFFICIENT_EVIDENCE"
                ),
                "avg_cui": avg_cui,
                "cui_percentage": round(avg_cui * 100.0, 1) if avg_cui is not None else None,
                "verified_mastered_concepts_total": sum(r["verified_mastered_count"] for r in c_rows),
                "avg_diagnostic_score": round(diag_avg, 1) if diag_avg is not None else None,
                "avg_progress_percentage": avg_prog,
            }
        )

    comparisons.sort(
        key=lambda x: (
            0 if x["avg_cui"] is not None else 1,
            -(x["avg_cui"] if x["avg_cui"] is not None else -1.0),
            -x["verified_mastered_concepts_total"],
            -x["evidenced_students_count"],
            x["college_id"],
        )
    )
    for idx, comp in enumerate(comparisons, start=1):
        comp["rank"] = idx

    log_event(
        db,
        action="head_admin_rankings_viewed",
        actor_user=actor_user,
        target_college_id=college_id,
        details={
            "scope": "head_admin",
            "college_id": college_id,
            "domain_id": domain_id,
            "colleges_compared": len(comparisons),
            "students_returned": len(ranked_students),
        },
    )

    return {
        "scope": "head_admin",
        "domain_id": domain_id,
        "domain_name": domain_obj.name if domain_obj else "All Domains",
        "total_colleges": len(comparisons),
        "methodology": METHODOLOGY_INFO,
        "college_comparisons": comparisons,
        "student_rankings": ranked_students,
    }
