import logging
import re
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.services.error_utils import safe_http_exception

from app.api.deps import get_db, get_current_user
from app.config import BACKEND_DIR
from app.models.user import User
from app.models.project import ProjectTemplate, StudentProject, ProjectMilestoneAttempt
from app.schemas.project import (
    ProjectTemplateResponse,
    StudentProjectResponse,
    FileSaveRequest,
    FileSaveResponse,
    DefenseSubmitRequest,
    ProjectReviewRequest,
    MilestoneAttemptResponse,
)
from app.services.project_registry import get_all_project_blueprints, get_project_blueprint, sync_project_templates_to_db
from app.services.project_storage_service import (
    execute_autosave_protocol,
    SecurityViolationException,
    WorkspaceConcurrencyConflictException,
    QuotaExceededException,
)
from app.services.project_service import (
    enroll_student_in_project,
    submit_project_defense,
    review_project_submission,
    emit_project_cui_evidence_server_derived,
    ProjectServiceException,
)
from app.services.project_runner_service import execute_milestone_tests_isolated

router = APIRouter(prefix="/projects", tags=["projects"])
logger = logging.getLogger("opportunity.projects")
STORAGE_BASE_PATH = BACKEND_DIR / "project_storage"

_SYNTHETIC_PLACEHOLDER_SLUG_RE = re.compile(r"^capstone-proj-\d+$")


def is_synthetic_project_placeholder(slug: str | None, title: str | None) -> bool:
    """Identifies test-generated placeholder project templates without mutating DB rows."""
    return bool(_SYNTHETIC_PLACEHOLDER_SLUG_RE.match(slug or "")) and (title or "") == "Full Stack Capstone System"


def _blueprint_to_template_response(bp: dict, catalog_index: int) -> ProjectTemplateResponse:
    return ProjectTemplateResponse(
        id=-(catalog_index + 1),
        slug=bp["slug"],
        domain_id=bp["domain_id"],
        title=bp["title"],
        difficulty_level=bp.get("difficulty_level", 1),
        tier=bp.get("tier", "foundational"),
        summary=bp["summary"],
        problem_statement=bp["problem_statement"],
        prerequisites=list(bp.get("prerequisites") or []),
        milestones=list(bp.get("milestones") or []),
        rubrics=dict(bp.get("rubrics") or {}),
        defense_questions=list(bp.get("defense_questions") or []),
        version=int(bp.get("version", 1)),
        test_suite_version=str(bp.get("test_suite_version", "v1.0.0")),
    )


@router.get("/catalog", response_model=list[ProjectTemplateResponse])
def get_project_catalog(
    domain_id: int | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(ProjectTemplate).filter(ProjectTemplate.is_active == True)
    if domain_id is not None:
        query = query.filter(ProjectTemplate.domain_id == domain_id)
    db_templates = [
        t for t in query.all()
        if not is_synthetic_project_placeholder(t.slug, t.title)
    ]
    results = [ProjectTemplateResponse.model_validate(t) for t in db_templates]
    present_slugs = {item.slug for item in results}

    # Include curated registry blueprints read-only when DB templates have not been synced yet
    for idx, bp in enumerate(get_all_project_blueprints()):
        if bp["slug"] in present_slugs:
            continue
        if domain_id is not None and bp["domain_id"] != domain_id:
            continue
        results.append(_blueprint_to_template_response(bp, idx))
    return results


@router.get("/catalog/{slug}", response_model=ProjectTemplateResponse)
def get_project_template_by_slug(
    slug: str,
    db: Session = Depends(get_db)
):
    tmpl = db.query(ProjectTemplate).filter(
        ProjectTemplate.slug == slug,
        ProjectTemplate.is_active == True
    ).first()
    if tmpl:
        return ProjectTemplateResponse.model_validate(tmpl)

    bp = get_project_blueprint(slug)
    if bp:
        all_bps = get_all_project_blueprints()
        idx = next((i for i, item in enumerate(all_bps) if item["slug"] == slug), 0)
        return _blueprint_to_template_response(bp, idx)

    raise HTTPException(status_code=404, detail="Project template not found.")


@router.post("/enroll/{slug}", response_model=StudentProjectResponse)
def enroll_in_project(
    slug: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        existing_tmpl = db.query(ProjectTemplate).filter(
            ProjectTemplate.slug == slug,
            ProjectTemplate.is_active == True
        ).first()
        if not existing_tmpl and get_project_blueprint(slug):
            sync_project_templates_to_db(db)
        project = enroll_student_in_project(db, current_user.id, slug, STORAGE_BASE_PATH)
        return project
    except ProjectServiceException as e:
        raise safe_http_exception(
            400,
            "Invalid project operation or submission.",
            e,
            logger=logger,
            context="projects.service_error",
        ) from e

@router.get("/my-projects", response_model=list[StudentProjectResponse])
def get_my_projects(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(StudentProject).filter(StudentProject.user_id == current_user.id).all()

@router.get("/{id}", response_model=StudentProjectResponse)
def get_project_by_id(
    id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(StudentProject).filter(
        StudentProject.id == id,
        StudentProject.user_id == current_user.id
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="Student project not found.")
    return project

@router.post("/{id}/files", response_model=FileSaveResponse)
def autosave_project_file(
    id: int,
    req: FileSaveRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        content_bytes = req.content.encode("utf-8")
        new_version, blob_hash = execute_autosave_protocol(
            db=db,
            base_storage_path=STORAGE_BASE_PATH,
            current_user_id=current_user.id,
            student_project_id=id,
            expected_workspace_version=req.expected_workspace_version,
            relative_path=req.path,
            content=content_bytes
        )
        return FileSaveResponse(
            success=True,
            workspace_version=new_version,
            content_hash=blob_hash
        )
    except WorkspaceConcurrencyConflictException as e:
        raise safe_http_exception(
            409,
            "Workspace version conflict. Please reload and try again.",
            e,
            logger=logger,
            context="projects.autosave",
        ) from e
    except QuotaExceededException as e:
        raise safe_http_exception(
            413,
            "Project workspace storage quota exceeded.",
            e,
            logger=logger,
            context="projects.autosave",
        ) from e
    except SecurityViolationException as e:
        raise safe_http_exception(
            400,
            "Invalid file path or project workspace restriction.",
            e,
            logger=logger,
            context="projects.autosave",
        ) from e

@router.get("/{id}/files/{path:path}")
def get_project_file_content(
    id: int,
    path: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(StudentProject).filter(
        StudentProject.id == id,
        StudentProject.user_id == current_user.id
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="Student project not found.")

    manifest = project.workspace_manifest or {}
    clean_path = path.replace("\\", "/")
    if clean_path not in manifest:
        raise HTTPException(status_code=404, detail=f"File '{clean_path}' not found in project manifest.")

    blob_hash = manifest[clean_path]["hash"]
    blob_file = STORAGE_BASE_PATH / f"project_{id}" / ".blobs" / blob_hash
    if not blob_file.exists():
        raise HTTPException(status_code=500, detail="Referenced blob file missing from storage.")

    with open(blob_file, "r", encoding="utf-8", errors="replace") as f:
        content = f.read()

    return {"path": clean_path, "content": content, "hash": blob_hash}

@router.post("/{id}/milestones/{index}/test", response_model=MilestoneAttemptResponse)
def test_project_milestone(
    id: int,
    index: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(StudentProject).filter(
        StudentProject.id == id,
        StudentProject.user_id == current_user.id
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="Student project not found.")

    attempt = execute_milestone_tests_isolated(
        db=db,
        student_project_id=id,
        milestone_index=index,
        base_storage_path=STORAGE_BASE_PATH
    )
    return attempt

@router.post("/{id}/milestones/{index}/submit")
def submit_project_milestone(
    id: int,
    index: int,
    attempt_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    attempt = db.query(ProjectMilestoneAttempt).filter(
        ProjectMilestoneAttempt.id == attempt_id,
        ProjectMilestoneAttempt.student_project_id == id
    ).first()
    if not attempt:
        raise HTTPException(status_code=404, detail="Milestone attempt not found.")
    if attempt.milestone_index != index:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Milestone attempt index does not match requested milestone.",
        )

    try:
        cui_emitted = emit_project_cui_evidence_server_derived(
            db=db,
            attempt_id=attempt_id,
            current_user_id=current_user.id
        )
    except SecurityViolationException as e:
        raise safe_http_exception(
            status.HTTP_403_FORBIDDEN,
            "Not authorized to submit this milestone attempt.",
            e,
            logger=logger,
            context="projects.submit_milestone",
        ) from e

    project = db.query(StudentProject).filter(
        StudentProject.id == id,
        StudentProject.user_id == current_user.id
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="Student project not found.")
    if attempt.passed and not attempt.is_infrastructure_failure and index == project.current_milestone_index:
        project.current_milestone_index += 1
        db.commit()

    return {
        "success": True,
        "attempt_passed": attempt.passed,
        "cui_evidence_emitted": cui_emitted,
        "current_milestone_index": project.current_milestone_index
    }

@router.post("/{id}/defense", response_model=StudentProjectResponse)
def submit_defense(
    id: int,
    req: DefenseSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        project = submit_project_defense(db, id, current_user.id, req.answers)
        return project
    except ProjectServiceException as e:
        raise safe_http_exception(
            400,
            "Invalid project operation or submission.",
            e,
            logger=logger,
            context="projects.service_error",
        ) from e

@router.post("/{id}/review")
def review_project(
    id: int,
    req: ProjectReviewRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        review = review_project_submission(
            db=db,
            student_project_id=id,
            reviewer_id=current_user.id,
            reviewer_role=current_user.role,
            college_id=current_user.college_id,
            review_type=req.review_type,
            rubric_evaluation=req.rubric_evaluation,
            comments=req.comments,
            decision=req.decision
        )
        return {
            "success": True,
            "review_id": review.id,
            "decision": review.decision,
            "project_status": review.student_project.status
        }
    except PermissionError as e:
        raise safe_http_exception(
            status.HTTP_403_FORBIDDEN,
            "Not authorized to review this project.",
            e,
            logger=logger,
            context="projects.review_project",
        ) from e
    except ProjectServiceException as e:
        raise safe_http_exception(
            400,
            "Invalid project operation or submission.",
            e,
            logger=logger,
            context="projects.service_error",
        ) from e
