import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.config import settings
from app.models.user import User
from app.models.project import StudentProject, ProjectCredential
from app.schemas.project import CredentialVerifyResponse
from app.services.error_utils import safe_http_exception
from app.services.portfolio_verification_service import (
    issue_project_credential,
    verify_project_credential,
    CredentialVerificationException,
)

logger = logging.getLogger("opportunity.portfolio")
router = APIRouter(prefix="/portfolio", tags=["portfolio"])

@router.get("/me")
def get_my_portfolio(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    projects = db.query(StudentProject).filter(
        StudentProject.user_id == current_user.id
    ).all()

    credentials = db.query(ProjectCredential).join(
        StudentProject, StudentProject.id == ProjectCredential.student_project_id
    ).filter(
        StudentProject.user_id == current_user.id
    ).all()

    return {
        "user_id": current_user.id,
        "full_name": current_user.full_name,
        "enrolled_projects_count": len(projects),
        "completed_projects_count": sum(1 for p in projects if p.status in ("submitted", "verified")),
        "verified_credentials_count": len(credentials),
        "projects": [
            {
                "id": p.id,
                "slug": p.template.slug if p.template else "unknown",
                "title": p.template.title if p.template else "Project",
                "tier": p.template.tier if p.template else "foundational",
                "status": p.status,
                "current_milestone_index": p.current_milestone_index,
                "submitted_at": p.submitted_at.isoformat() if p.submitted_at else None,
                "completed_at": p.completed_at.isoformat() if p.completed_at else None,
            }
            for p in projects
        ],
        "credentials": [
            {
                "credential_id": c.credential_id,
                "project_id": c.student_project_id,
                "verification_tier": c.verification_tier,
                "issued_at": c.issued_at.isoformat() if c.issued_at else None,
                "expires_at": c.expires_at.isoformat() if c.expires_at else None,
            }
            for c in credentials
        ]
    }

@router.post("/credentials/issue/{project_id}")
def issue_credential(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(StudentProject).filter(
        StudentProject.id == project_id,
        StudentProject.user_id == current_user.id
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="Student project not found.")

    if project.status not in ("submitted", "verified"):
        raise HTTPException(
            status_code=400,
            detail=f"Project must be submitted or verified to issue credential (current status: {project.status})."
        )

    try:
        secret_key = settings.get_credential_signing_key()
        cred = issue_project_credential(
            db=db,
            student_project_id=project_id,
            secret_key=secret_key,
            key_id=settings.CREDENTIAL_SIGNING_KEY_ID,
            verification_tier="automated_hidden_and_rubric"
        )
        return {
            "success": True,
            "credential_id": cred.credential_id,
            "verification_tier": cred.verification_tier,
            "hmac_signature": cred.hmac_signature,
            "issued_at": cred.issued_at.isoformat(),
            "expires_at": cred.expires_at.isoformat()
        }
    except CredentialVerificationException as e:
        raise safe_http_exception(
            400,
            "Unable to issue portfolio credential for this project.",
            e,
            logger=logger,
            context="portfolio.issue_credential",
        ) from e

@router.get("/verify/{credential_id}", response_model=CredentialVerifyResponse)
def verify_credential(
    credential_id: str,
    db: Session = Depends(get_db)
):
    secret_key = settings.get_credential_signing_key()
    legacy_secret_key = settings.get_credential_legacy_signing_key()
    verification_keys = settings.get_credential_verification_keys()
    result = verify_project_credential(
        db,
        credential_id,
        secret_key,
        legacy_secret_key=legacy_secret_key,
        verification_keys=verification_keys,
        active_key_id=settings.CREDENTIAL_SIGNING_KEY_ID,
    )
    return result
