import hashlib
from datetime import datetime, timezone
from pathlib import Path
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.models.project import (
    ProjectTemplate,
    StudentProject,
    ProjectMilestoneAttempt,
    ProjectCUIEvidenceLedger,
    ProjectReview,
)
from app.services.understanding_service import record_understanding_evidence
from app.services.project_storage_service import (
    stage_immutable_blob_atomic_noreplace,
    reconcile_active_workspace_from_authoritative_manifest,
    SecurityViolationException,
)

class ProjectServiceException(Exception): pass

def emit_project_cui_evidence_server_derived(
    db: Session,
    attempt_id: int,
    current_user_id: int
) -> bool:
    db.connection().execute(text("BEGIN IMMEDIATE"))
    try:
        attempt = db.query(ProjectMilestoneAttempt).filter(ProjectMilestoneAttempt.id == attempt_id).first()
        if not attempt:
            raise SecurityViolationException("Milestone attempt record not found.")

        project = db.query(StudentProject).filter(
            StudentProject.id == attempt.student_project_id,
            StudentProject.user_id == current_user_id,
            StudentProject.status == "in_progress"
        ).first()
        if not project:
            raise SecurityViolationException("Project ownership validation failed.")

        template = project.template
        if not template:
            raise SecurityViolationException("Project template not associated.")

        # Strict version alignment check
        if attempt.milestone_version != template.version:
            raise SecurityViolationException(
                f"Attempt milestone version {attempt.milestone_version} does not match template version {template.version}."
            )
        if attempt.test_suite_version != template.test_suite_version:
            raise SecurityViolationException(
                f"Attempt test suite version {attempt.test_suite_version} does not match template version {template.test_suite_version}."
            )

        # Zero CUI side effects on infrastructure failure
        if attempt.is_infrastructure_failure:
            db.rollback()
            return False

        # Hint disqualification (hint level >= 3 disqualifies from CUI credit)
        if attempt.hint_level_unlocked >= 3 or attempt.hint_disqualified_for_cui:
            db.rollback()
            return False

        # Completion & score threshold gates
        if not attempt.passed or attempt.functional_score < 0.80 or attempt.rubric_score < 0.75:
            db.rollback()
            return False

        # Milestone Type & Dual Verification for Fault Repair
        if attempt.milestone_type == "feature_implementation":
            evidence_type = "transfer"
        elif attempt.milestone_type == "fault_repair":
            if not (attempt.defect_reproduced_pre_patch and attempt.defect_repaired_post_patch):
                db.rollback()
                return False
            evidence_type = "debug"
        else:
            db.rollback()
            return False

        multiplier = 1.00 if attempt.hint_level_unlocked in (0, 1) else 0.90
        clamped_score = max(0.0, min(1.0, attempt.functional_score * multiplier))
        task_key = f"proj_{project.id}_v{attempt.milestone_version}_m{attempt.milestone_index}_{evidence_type}"

        # Concept IDs derived strictly from versioned template milestone spec
        milestones = template.milestones or []
        if attempt.milestone_index >= len(milestones):
            db.rollback()
            return False

        milestone_spec = milestones[attempt.milestone_index]
        authoritative_concept_ids = milestone_spec.get("concept_ids", [])

        emitted_any = False
        for cid in authoritative_concept_ids:
            existing = db.query(ProjectCUIEvidenceLedger).filter(
                ProjectCUIEvidenceLedger.student_project_id == project.id,
                ProjectCUIEvidenceLedger.milestone_index == attempt.milestone_index,
                ProjectCUIEvidenceLedger.milestone_version == attempt.milestone_version,
                ProjectCUIEvidenceLedger.evidence_type == evidence_type,
                ProjectCUIEvidenceLedger.concept_id == cid
            ).first()

            if existing:
                continue

            ledger_entry = ProjectCUIEvidenceLedger(
                student_project_id=project.id,
                milestone_index=attempt.milestone_index,
                milestone_version=attempt.milestone_version,
                evidence_type=evidence_type,
                milestone_attempt_id=attempt.id,
                task_key=task_key,
                concept_id=cid,
                emitted_score=clamped_score,
                hint_level=attempt.hint_level_unlocked
            )
            db.add(ledger_entry)

            record_understanding_evidence(
                db=db,
                user_id=current_user_id,
                concept_id=cid,
                attempt_type=evidence_type,
                score=clamped_score,
                passed=True,
                submission_payload={"task_key": task_key, "project_id": project.id},
                feedback_details={"evaluation_mode": "project_milestone", "hint_level": attempt.hint_level_unlocked}
            )
            emitted_any = True

        db.commit()
        return emitted_any
    except Exception:
        db.rollback()
        raise

def enroll_student_in_project(
    db: Session,
    user_id: int,
    template_slug: str,
    base_storage_path: Path
) -> StudentProject:
    template = db.query(ProjectTemplate).filter(
        ProjectTemplate.slug == template_slug,
        ProjectTemplate.is_active == True
    ).first()
    if not template:
        raise ProjectServiceException(f"Active project template '{template_slug}' not found.")

    # Check for existing enrollment
    existing = db.query(StudentProject).filter(
        StudentProject.user_id == user_id,
        StudentProject.template_id == template.id
    ).first()
    if existing:
        return existing

    # Create workspace with starter files
    starter_manifest = {}
    db.connection().execute(text("BEGIN IMMEDIATE"))
    project = StudentProject(
        user_id=user_id,
        template_id=template.id,
        status="in_progress",
        current_milestone_index=0,
        workspace_version=1,
        workspace_manifest={},
        rubric_scores={},
        defense_submission={},
    )
    db.add(project)
    db.flush()

    for rel_path, content_str in (template.starter_files or {}).items():
        content_bytes = content_str.encode("utf-8")
        blob_hash = stage_immutable_blob_atomic_noreplace(base_storage_path, project.id, content_bytes)
        starter_manifest[rel_path] = {"hash": blob_hash, "size": len(content_bytes)}

    project.workspace_manifest = starter_manifest
    db.commit()

    # Reconcile starter files to active workspace
    reconcile_active_workspace_from_authoritative_manifest(
        db, base_storage_path, project.id, 1, starter_manifest
    )

    return project

def submit_project_defense(
    db: Session,
    student_project_id: int,
    current_user_id: int,
    answers: dict[str, str]
) -> StudentProject:
    project = db.query(StudentProject).filter(
        StudentProject.id == student_project_id,
        StudentProject.user_id == current_user_id
    ).first()
    if not project:
        raise ProjectServiceException("Student project not found.")

    template = project.template
    defense_questions = template.defense_questions or []
    if len(answers) < len(defense_questions):
        raise ProjectServiceException(f"All {len(defense_questions)} defense questions must be answered.")

    project.defense_submission = answers
    project.status = "submitted"
    project.submitted_at = datetime.now(timezone.utc)
    db.commit()
    return project

def review_project_submission(
    db: Session,
    student_project_id: int,
    reviewer_id: int,
    college_id: int | None,
    review_type: str,
    rubric_evaluation: dict,
    comments: str,
    decision: str,
    reviewer_role: str | None = None,
) -> ProjectReview:
    project = db.query(StudentProject).filter(StudentProject.id == student_project_id).first()
    if not project:
        raise ProjectServiceException("Student project not found.")

    if reviewer_id == project.user_id:
        raise ProjectServiceException("Self-review is strictly prohibited.")

    normalized_type = (review_type or "").strip().upper()
    if normalized_type not in ("PEER", "FACULTY", "ADMIN"):
        raise ProjectServiceException("review_type must be PEER, FACULTY, or ADMIN.")

    if decision not in ("APPROVED", "CHANGES_REQUESTED"):
        raise ProjectServiceException("Decision must be either APPROVED or CHANGES_REQUESTED.")

    if reviewer_role is None:
        from app.models.user import User
        reviewer_obj = db.query(User).filter(User.id == reviewer_id).first()
        reviewer_role = reviewer_obj.role if reviewer_obj else ""

    owner_college_id = project.user.college_id if project.user else None

    if normalized_type in ("FACULTY", "ADMIN"):
        if reviewer_role not in ("college_admin", "head_admin"):
            raise PermissionError("Only faculty or platform administrators may submit FACULTY or ADMIN project reviews.")
        if reviewer_role == "college_admin" and (not college_id or owner_college_id != college_id):
            raise PermissionError("College Administrators may only verify projects for students in their own institution.")
    else:
        # PEER reviews are restricted to students in the same institution and never verify project status
        if reviewer_role != "student":
            raise PermissionError("Only students may submit PEER reviews.")
        if not college_id or owner_college_id != college_id:
            raise PermissionError("Peer reviews are restricted to students in the same institution.")

    review = ProjectReview(
        student_project_id=student_project_id,
        reviewer_id=reviewer_id,
        college_id=college_id,
        review_type=normalized_type,
        rubric_evaluation=rubric_evaluation,
        comments=comments,
        decision=decision,
    )
    db.add(review)

    # Only authorized FACULTY/ADMIN authority can transition project verification state
    if normalized_type in ("FACULTY", "ADMIN"):
        if decision == "APPROVED":
            if project.status != "submitted":
                raise ProjectServiceException("Only submitted projects can be verified by faculty or admin review.")
            project.status = "verified"
            project.completed_at = datetime.now(timezone.utc)
        else:
            project.status = "in_progress"

    db.commit()
    return review
