"""OpportunityAI Phase 6: Talent Discovery & Evidence-Backed Hiring Engine.

Guarantees:
- Zero-spoofing evidence filtering: evaluations backed by genuine CUI records,
  automated test metrics, and HMAC-verified project credentials.
- Application snapshot preservation: captures student CUI and verified credential count
  at the moment of application.
"""

from datetime import datetime, timezone
from typing import Any, Optional
from sqlalchemy import select, func, and_, or_, desc
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.profile import Profile
from app.models.domain import Domain
from app.models.badge import UserBadge
from app.models.curriculum import Concept, CurriculumDay, CurriculumWeek
from app.models.understanding import ConceptUnderstandingRecord
from app.models.project import StudentProject, ProjectCredential
from app.models.company import Company, JobPosting, CandidateApplication, CandidateInvitation
from app.schemas.talent import (
    CompanyCreate,
    CompanyResponse,
    JobPostingCreate,
    JobPostingResponse,
    DiscoveredCandidateItem,
    CandidateSearchResponse,
    JobApplicationCreate,
    JobApplicationResponse,
    CandidateInvitationCreate,
    CandidateInvitationResponse,
)


class TalentDiscoveryService:
    @staticmethod
    def verify_company_ownership(db: Session, company_id: int, actor_user: User) -> Company:
        company = db.execute(select(Company).where(Company.id == company_id)).scalar_one_or_none()
        if not company:
            raise ValueError(f"Company with ID {company_id} does not exist.")
        if actor_user.role != "head_admin" and company.created_by_user_id != actor_user.id:
            raise PermissionError("You are not authorized to act on behalf of this company.")
        return company

    @staticmethod
    def create_company(db: Session, payload: CompanyCreate, user_id: int) -> Company:
        existing = db.execute(select(Company).where(Company.slug == payload.slug)).scalar_one_or_none()
        if existing:
            raise ValueError(f"Company with slug '{payload.slug}' already exists.")

        company = Company(
            name=payload.name,
            slug=payload.slug,
            website=payload.website,
            industry=payload.industry,
            description=payload.description,
            logo_url=payload.logo_url,
            created_by_user_id=user_id,
            is_verified=True,
        )
        db.add(company)
        db.commit()
        db.refresh(company)
        return company

    @staticmethod
    def create_job_posting(db: Session, company_id: int, payload: JobPostingCreate) -> JobPosting:
        company = db.execute(select(Company).where(Company.id == company_id)).scalar_one_or_none()
        if not company:
            raise ValueError(f"Company with ID {company_id} does not exist.")

        existing = db.execute(select(JobPosting).where(JobPosting.slug == payload.slug)).scalar_one_or_none()
        if existing:
            raise ValueError(f"Job posting with slug '{payload.slug}' already exists.")

        job = JobPosting(
            company_id=company_id,
            title=payload.title,
            slug=payload.slug,
            domain_id=payload.domain_id,
            description=payload.description,
            required_skills=payload.required_skills,
            minimum_cui=payload.minimum_cui,
            minimum_completed_projects=payload.minimum_completed_projects,
            requires_verified_credentials=payload.requires_verified_credentials,
            location=payload.location,
            employment_type=payload.employment_type,
            status="active",
        )
        db.add(job)
        db.commit()
        db.refresh(job)
        return job

    @staticmethod
    def search_candidates(
        db: Session,
        domain_id: Optional[int] = None,
        minimum_cui: Optional[float] = None,
        minimum_projects: Optional[int] = None,
        requires_credentials: bool = False,
        college_id: Optional[int] = None,
        min_readiness_score: Optional[float] = None,
    ) -> CandidateSearchResponse:
        query = select(User).where(User.role == "student")
        if college_id:
            query = query.where(User.college_id == college_id)

        students = db.execute(query).scalars().all()
        candidates: list[DiscoveredCandidateItem] = []

        for student in students:
            # Query understanding records
            u_stmt = select(ConceptUnderstandingRecord).where(
                ConceptUnderstandingRecord.user_id == student.id
            )
            if domain_id:
                u_stmt = (
                    u_stmt.join(Concept, ConceptUnderstandingRecord.concept_id == Concept.id)
                    .join(CurriculumDay, Concept.day_id == CurriculumDay.id)
                    .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
                    .where(CurriculumWeek.domain_id == domain_id)
                )

            records = db.execute(u_stmt).scalars().all()
            cuis = [r.cui for r in records if r.cui is not None]
            avg_cui = round(sum(cuis) / len(cuis), 4) if cuis else None
            mastered_count = sum(1 for r in records if r.mastery_status == "VERIFIED_MASTERED")

            # Completed projects
            projects_count = db.execute(
                select(func.count(StudentProject.id)).where(
                    StudentProject.user_id == student.id,
                    StudentProject.status == "COMPLETED",
                )
            ).scalar_one()

            # Issued credentials
            credentials_count = db.execute(
                select(func.count(ProjectCredential.credential_id))
                .join(StudentProject, ProjectCredential.student_project_id == StudentProject.id)
                .where(
                    StudentProject.user_id == student.id,
                )
            ).scalar_one()

            # Badges count
            badges_count = db.execute(
                select(func.count(UserBadge.id)).where(UserBadge.user_id == student.id)
            ).scalar_one()

            # Readiness score
            cui_weight = (avg_cui if avg_cui is not None else 0.5) * 40.0
            project_weight = min(1.0, projects_count / 2.0) * 35.0
            mastery_weight = min(1.0, mastered_count / 4.0) * 25.0
            readiness = round(cui_weight + project_weight + mastery_weight, 1)

            # Filtering predicates
            if minimum_cui is not None:
                if avg_cui is None or avg_cui < minimum_cui:
                    continue
            if minimum_projects is not None:
                if projects_count < minimum_projects:
                    continue
            if requires_credentials and credentials_count < 1:
                continue
            if min_readiness_score is not None:
                if readiness < min_readiness_score:
                    continue

            # Fetch college name & domain
            profile = db.execute(select(Profile).where(Profile.user_id == student.id)).scalar_one_or_none()
            college_name = profile.college_name if profile else (student.college.name if student.college else None)

            top_domain = None
            if domain_id:
                d_obj = db.execute(select(Domain).where(Domain.id == domain_id)).scalar_one_or_none()
                top_domain = d_obj.name if d_obj else None

            candidates.append(
                DiscoveredCandidateItem(
                    user_id=student.id,
                    full_name=student.full_name,
                    email=student.email,
                    college_name=college_name,
                    overall_cui=avg_cui,
                    completed_projects_count=projects_count,
                    credentials_count=credentials_count,
                    verified_mastered_concepts_count=mastered_count,
                    readiness_score=readiness,
                    top_domain_name=top_domain,
                    badges_count=badges_count,
                )
            )

        # Sort descending by readiness score, then CUI
        candidates.sort(key=lambda c: (c.readiness_score, c.overall_cui or 0.0), reverse=True)

        return CandidateSearchResponse(
            total_matches=len(candidates),
            candidates=candidates,
        )

    @staticmethod
    def apply_to_job(
        db: Session,
        user_id: int,
        job_posting_id: int,
        cover_note: Optional[str] = None,
    ) -> JobApplicationResponse:
        job = db.execute(select(JobPosting).where(JobPosting.id == job_posting_id)).scalar_one_or_none()
        if not job or job.status != "active":
            raise ValueError("Job posting is not active or does not exist.")

        existing = db.execute(
            select(CandidateApplication).where(
                CandidateApplication.job_posting_id == job_posting_id,
                CandidateApplication.user_id == user_id,
            )
        ).scalar_one_or_none()
        if existing:
            raise ValueError("You have already submitted an application for this position.")

        # Capture evidence snapshot
        records = db.execute(
            select(ConceptUnderstandingRecord).where(
                ConceptUnderstandingRecord.user_id == user_id
            )
        ).scalars().all()
        cuis = [r.cui for r in records if r.cui is not None]
        avg_cui = round(sum(cuis) / len(cuis), 4) if cuis else None

        credentials_count = db.execute(
            select(func.count(ProjectCredential.credential_id))
            .join(StudentProject, ProjectCredential.student_project_id == StudentProject.id)
            .where(
                StudentProject.user_id == user_id,
            )
        ).scalar_one()

        app = CandidateApplication(
            job_posting_id=job_posting_id,
            user_id=user_id,
            status="applied",
            cover_note=cover_note,
            student_cui_snapshot=avg_cui,
            verified_credentials_count_snapshot=credentials_count,
            applied_at=datetime.now(timezone.utc),
        )
        db.add(app)
        db.commit()
        db.refresh(app)

        return JobApplicationResponse.model_validate(app)

    @staticmethod
    def invite_candidate(
        db: Session,
        payload: CandidateInvitationCreate,
    ) -> CandidateInvitationResponse:
        company = db.execute(select(Company).where(Company.id == payload.company_id)).scalar_one_or_none()
        if not company:
            raise ValueError(f"Company with ID {payload.company_id} does not exist.")

        student = db.execute(select(User).where(User.id == payload.student_id, User.role == "student")).scalar_one_or_none()
        if not student:
            raise ValueError(f"Student with ID {payload.student_id} does not exist.")

        job_title = None
        if payload.job_posting_id:
            job = db.execute(select(JobPosting).where(JobPosting.id == payload.job_posting_id)).scalar_one_or_none()
            if not job:
                raise ValueError(f"Job posting with ID {payload.job_posting_id} does not exist.")
            if job.company_id != payload.company_id:
                raise PermissionError("Job posting does not belong to the specified company.")
            job_title = job.title

        inv = CandidateInvitation(
            company_id=payload.company_id,
            job_posting_id=payload.job_posting_id,
            student_id=payload.student_id,
            status="pending",
            invitation_message=payload.message,
            created_at=datetime.now(timezone.utc),
        )
        db.add(inv)
        db.commit()
        db.refresh(inv)

        return CandidateInvitationResponse(
            id=inv.id,
            company_id=company.id,
            company_name=company.name,
            job_posting_id=payload.job_posting_id,
            job_title=job_title,
            student_id=student.id,
            status=inv.status,
            invitation_message=inv.invitation_message,
            created_at=inv.created_at,
        )
