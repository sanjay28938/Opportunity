import logging
from typing import Any, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import (
    get_db,
    get_current_user,
    require_student,
    require_hr,
    require_hr_or_admin,
)
from app.models.user import User
from app.models.company import Company, JobPosting, CandidateApplication, CandidateInvitation
from app.schemas.talent import (
    CompanyCreate,
    CompanyResponse,
    JobPostingCreate,
    JobPostingResponse,
    CandidateSearchResponse,
    JobApplicationCreate,
    JobApplicationResponse,
    CandidateInvitationCreate,
    CandidateInvitationResponse,
)
from app.services.error_utils import safe_http_exception

logger = logging.getLogger("opportunity.talent")
from app.services.talent_discovery_service import TalentDiscoveryService

router = APIRouter(prefix="/api/talent", tags=["talent-discovery"])


@router.post(
    "/companies",
    response_model=CompanyResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a company hiring profile",
)
def create_company(
    payload: CompanyCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_hr),
) -> CompanyResponse:
    try:
        company = TalentDiscoveryService.create_company(db=db, payload=payload, user_id=current_user.id)
        return CompanyResponse.model_validate(company)
    except ValueError as e:
        raise safe_http_exception(
            status.HTTP_400_BAD_REQUEST,
            "Invalid talent request parameters.",
            e,
            logger=logger,
            context="talent",
        ) from e


@router.get(
    "/companies",
    response_model=list[CompanyResponse],
    summary="List registered employer companies",
)
def list_companies(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_hr),
) -> list[CompanyResponse]:
    stmt = select(Company)
    if current_user.role != "head_admin":
        stmt = stmt.where(Company.created_by_user_id == current_user.id)
    companies = db.execute(stmt.order_by(Company.name.asc())).scalars().all()
    return [CompanyResponse.model_validate(c) for c in companies]


@router.post(
    "/jobs",
    response_model=JobPostingResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new job or internship listing",
)
def create_job(
    company_id: int = Query(...),
    payload: JobPostingCreate = ...,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_hr),
) -> JobPostingResponse:
    try:
        TalentDiscoveryService.verify_company_ownership(db=db, company_id=company_id, actor_user=current_user)
        job = TalentDiscoveryService.create_job_posting(db=db, company_id=company_id, payload=payload)
        return JobPostingResponse.model_validate(job)
    except PermissionError as e:
        raise safe_http_exception(
            status.HTTP_403_FORBIDDEN,
            "Not authorized to perform this company operation.",
            e,
            logger=logger,
            context="talent",
        ) from e
    except ValueError as e:
        raise safe_http_exception(
            status.HTTP_400_BAD_REQUEST,
            "Invalid talent request parameters.",
            e,
            logger=logger,
            context="talent",
        ) from e


@router.get(
    "/jobs",
    response_model=list[JobPostingResponse],
    summary="List active job and internship postings",
)
def list_jobs(
    domain_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[JobPostingResponse]:
    if current_user.role == "hr_pending":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="HR approval pending.")
    stmt = select(JobPosting).where(JobPosting.status == "active")
    if current_user.role == "hr":
        stmt = stmt.join(Company, JobPosting.company_id == Company.id).where(
            Company.created_by_user_id == current_user.id
        )
    if domain_id:
        stmt = stmt.where(JobPosting.domain_id == domain_id)
    jobs = db.execute(stmt.order_by(JobPosting.created_at.desc())).scalars().all()
    return [JobPostingResponse.model_validate(j) for j in jobs]


@router.get(
    "/jobs/{job_id}",
    response_model=JobPostingResponse,
    summary="Get details of a job posting",
)
def get_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> JobPostingResponse:
    if current_user.role == "hr_pending":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="HR approval pending.")
    job = db.execute(select(JobPosting).where(JobPosting.id == job_id)).scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")
    if current_user.role == "hr":
        try:
            TalentDiscoveryService.verify_company_ownership(db=db, company_id=job.company_id, actor_user=current_user)
        except PermissionError as exc:
            raise safe_http_exception(
                status.HTTP_403_FORBIDDEN,
                "Not authorized to view this job posting.",
                exc,
                logger=logger,
                context="talent.get_job",
            ) from exc
    return JobPostingResponse.model_validate(job)


@router.get(
    "/search",
    response_model=CandidateSearchResponse,
    summary="Evidence-backed student talent discovery search",
)
def search_candidates(
    domain_id: Optional[int] = Query(None),
    min_cui: Optional[float] = Query(None, ge=0.0, le=1.0),
    min_projects: Optional[int] = Query(None, ge=0),
    requires_credentials: bool = Query(False),
    college_id: Optional[int] = Query(None),
    min_readiness: Optional[float] = Query(None, ge=0.0, le=100.0),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_hr_or_admin),
) -> CandidateSearchResponse:
    effective_college_id = college_id
    if current_user.role == "college_admin":
        if college_id is not None and college_id != current_user.college_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="College Administrators can only search students within their own institution.",
            )
        if not current_user.college_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="College Administrator account is not bound to an institution.",
            )
        effective_college_id = current_user.college_id

    return TalentDiscoveryService.search_candidates(
        db=db,
        domain_id=domain_id,
        minimum_cui=min_cui,
        minimum_projects=min_projects,
        requires_credentials=requires_credentials,
        college_id=effective_college_id,
        min_readiness_score=min_readiness,
    )


@router.post(
    "/jobs/{job_id}/apply",
    response_model=JobApplicationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Apply to a job with verified competency snapshot",
)
def apply_to_job(
    job_id: int,
    payload: JobApplicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
) -> JobApplicationResponse:
    try:
        return TalentDiscoveryService.apply_to_job(
            db=db,
            user_id=current_user.id,
            job_posting_id=job_id,
            cover_note=payload.cover_note,
        )
    except ValueError as e:
        raise safe_http_exception(
            status.HTTP_400_BAD_REQUEST,
            "Invalid talent request parameters.",
            e,
            logger=logger,
            context="talent",
        ) from e


@router.post(
    "/invitations",
    response_model=CandidateInvitationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Send interview or technical assessment invitation to a candidate",
)
def invite_candidate(
    payload: CandidateInvitationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_hr),
) -> CandidateInvitationResponse:
    try:
        TalentDiscoveryService.verify_company_ownership(db=db, company_id=payload.company_id, actor_user=current_user)
        return TalentDiscoveryService.invite_candidate(db=db, payload=payload)
    except PermissionError as e:
        raise safe_http_exception(
            status.HTTP_403_FORBIDDEN,
            "Not authorized to perform this company operation.",
            e,
            logger=logger,
            context="talent",
        ) from e
    except ValueError as e:
        raise safe_http_exception(
            status.HTTP_400_BAD_REQUEST,
            "Invalid talent request parameters.",
            e,
            logger=logger,
            context="talent",
        ) from e


@router.get(
    "/my-applications",
    response_model=list[JobApplicationResponse],
    summary="List applications submitted by current student",
)
def get_my_applications(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
) -> list[JobApplicationResponse]:
    apps = db.execute(
        select(CandidateApplication)
        .where(CandidateApplication.user_id == current_user.id)
        .order_by(CandidateApplication.applied_at.desc())
    ).scalars().all()
    return [JobApplicationResponse.model_validate(a) for a in apps]
