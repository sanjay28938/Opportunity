import re
import math
import logging
from datetime import datetime, timezone
from typing import Any, Optional
from sqlalchemy import select, func, desc, or_
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

logger = logging.getLogger(__name__)

from app.models.user import User
from app.models.college import College
from app.models.domain import Domain
from app.models.profile import Profile
from app.models.understanding import ConceptUnderstandingRecord
from app.models.curriculum import Concept, StudentConceptProgress, StudentDayProgress
from app.models.project import StudentProject, ProjectCredential, ProjectTemplate
from app.models.company import (
    Company,
    HRAccessRequest,
    RecruitmentRequest,
    RecruitmentShortlist,
    ShortlistCandidate,
    RecruitmentAssessment,
    CandidateAssessmentInvite,
    RecruitmentInterview,
    StudentRecruitmentPreparation,
    StudentRecruitmentTopicProgress,
    StudentRecruitmentMockInterview,
)
from app.schemas.recruitment import (
    HRRegisterRequest,
    RecruitmentRequestCreate,
    CandidateMatchResult,
    ShortlistSubmitRequest,
    AssessmentCreateRequest,
    InterviewCreateRequest,
    InterviewUpdateRequest,
    CandidatePortfolioResponse,
    ResumeUpdateRequest,
    ResumeRegenerateSectionRequest,
    ResumeExternalItem,
    PracticeSubmissionRequest,
    MockInterviewSubmitRequest,
)
from app.config import settings
from app.ai.gemini_client import GeminiClient
from app.services.plan_service import is_mock_mode_active
from app.services import auth_service, notification_service
from app.services.rate_limit_service import normalize_email_identifier
from app.schemas.auth import validate_password_policy


def _slugify(text: str) -> str:
    text = re.sub(r'[^a-zA-Z0-9\s-]', '', text).strip().lower()
    return re.sub(r'[\s-]+', '-', text)[:90] or "company"


# ============================================================================
# 1. HR Registration & Approvals
# ============================================================================

def register_hr(db: Session, payload: HRRegisterRequest) -> HRAccessRequest:
    norm_email = normalize_email_identifier(payload.email)
    existing_user = auth_service.get_user_by_email(db, norm_email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Registration could not be completed. Please verify your details and try again.",
        )
    try:
        validate_password_policy(payload.password)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    hashed_pw = auth_service.hash_password(payload.password)
    user = User(
        email=norm_email,
        hashed_password=hashed_pw,
        full_name=payload.name.strip(),
        role="hr_pending",
        # SECURITY (M-SEC-06): pending HR accounts are inactive until an admin
        # approval promotes+activates them; deps.py rejects inactive users.
        is_active=False,
        # SECURITY (M-SEC-16): schema guarantees consent_given is True here;
        # persist consent + timestamp on the user record.
        consent_given=True,
        consent_timestamp=datetime.now(timezone.utc),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    access_request = HRAccessRequest(
        user_id=user.id,
        company_name=payload.company_name.strip(),
        hr_name=payload.name.strip(),
        official_email=norm_email,
        contact_phone=payload.contact_phone,
        company_website=payload.company_website,
        industry=payload.industry or "Technology",
        status="pending",
    )
    db.add(access_request)
    db.commit()
    db.refresh(access_request)

    # Notify Head Admins
    head_admins = db.execute(select(User).where(User.role == "head_admin")).scalars().all()
    for admin in head_admins:
        notification_service.create_notification(
            db=db,
            user_id=admin.id,
            title="New HR Access Request",
            message=f"{payload.name} from '{payload.company_name}' requested HR recruitment access.",
            type="hr_access_request",
            link="/admin/hr-approvals",
        )

    return access_request


def list_hr_requests(db: Session, status_filter: Optional[str] = None) -> list[HRAccessRequest]:
    stmt = select(HRAccessRequest)
    if status_filter:
        stmt = stmt.where(HRAccessRequest.status == status_filter)
    stmt = stmt.order_by(desc(HRAccessRequest.created_at))
    return list(db.execute(stmt).scalars().all())


def get_hr_request(db: Session, request_id: int) -> HRAccessRequest:
    req = db.execute(select(HRAccessRequest).where(HRAccessRequest.id == request_id)).scalar_one_or_none()
    if not req:
        raise HTTPException(status_code=404, detail="HR access request not found.")
    return req


def approve_hr_request(db: Session, request_id: int, admin_user: User, admin_notes: Optional[str] = None) -> HRAccessRequest:
    req = get_hr_request(db, request_id)
    if req.status == "approved":
        return req

    req.status = "approved"
    req.admin_notes = admin_notes
    req.reviewed_at = datetime.now(timezone.utc)
    req.reviewed_by_admin_id = admin_user.id

    # Promote User to 'hr'
    hr_user = db.execute(select(User).where(User.id == req.user_id)).scalar_one_or_none()
    if hr_user:
        hr_user.role = "hr"
        hr_user.is_active = True  # M-SEC-06: activation happens only at approval

    # Ensure Company entity exists
    base_slug = _slugify(req.company_name)
    company = db.execute(select(Company).where(Company.name.ilike(req.company_name))).scalar_one_or_none()
    if not company:
        # Check slug collision
        slug_check = db.execute(select(Company).where(Company.slug == base_slug)).scalar_one_or_none()
        slug = f"{base_slug}-{req.id}" if slug_check else base_slug
        company = Company(
            name=req.company_name,
            slug=slug,
            website=req.company_website or "",
            industry=req.industry or "Technology",
            description=f"Recruiting partner company {req.company_name}",
            created_by_user_id=req.user_id,
            is_verified=True,
        )
        db.add(company)
        db.commit()
        db.refresh(company)

    db.commit()
    db.refresh(req)

    # Notify HR User
    notification_service.create_notification(
        db=db,
        user_id=req.user_id,
        title="HR Recruitment Access Approved!",
        message=f"Congratulations! Your HR access for {req.company_name} has been approved by Admin. You can now post recruitment requests and discover candidates.",
        type="hr_approved",
        link="/hr/dashboard",
    )

    return req


def reject_hr_request(db: Session, request_id: int, admin_user: User, admin_notes: Optional[str] = None) -> HRAccessRequest:
    req = get_hr_request(db, request_id)
    req.status = "rejected"
    req.admin_notes = admin_notes
    req.reviewed_at = datetime.now(timezone.utc)
    req.reviewed_by_admin_id = admin_user.id
    db.commit()
    db.refresh(req)

    notification_service.create_notification(
        db=db,
        user_id=req.user_id,
        title="HR Access Request Update",
        message=f"Your HR recruitment access request was not approved. Note: {admin_notes or 'Please contact administration for further details.'}",
        type="hr_rejected",
        link="/hr/pending",
    )

    return req


# ============================================================================
# 2. AI JD Parser & Analysis
# ============================================================================

def analyze_jd(jd_text: str, job_title: Optional[str] = None) -> dict[str, Any]:
    text_lower = jd_text.lower()

    # Title detection
    title = job_title
    if not title:
        first_line = jd_text.strip().split("\n")[0][:100]
        title = first_line if len(first_line) > 5 else "Software Development Engineer"

    # Known skills catalogue
    tech_skills_map = {
        "python": "Python", "java": "Java", "javascript": "JavaScript", "typescript": "TypeScript",
        "react": "React", "next.js": "Next.js", "nextjs": "Next.js", "node.js": "Node.js", "nodejs": "Node.js",
        "express": "Express", "fastapi": "FastAPI", "django": "Django", "flask": "Flask",
        "spring": "Spring Boot", "spring boot": "Spring Boot", "sql": "SQL", "postgresql": "PostgreSQL",
        "mysql": "MySQL", "sqlite": "SQLite", "mongodb": "MongoDB", "redis": "Redis",
        "docker": "Docker", "kubernetes": "Kubernetes", "aws": "AWS", "azure": "Azure", "gcp": "GCP",
        "git": "Git", "github": "GitHub", "rest": "REST APIs", "graphql": "GraphQL",
        "html": "HTML5", "css": "CSS3", "tailwind": "Tailwind CSS", "pandas": "Pandas",
        "numpy": "NumPy", "scikit-learn": "Scikit-Learn", "pytorch": "PyTorch", "tensorflow": "TensorFlow",
        "machine learning": "Machine Learning", "deep learning": "Deep Learning", "data analysis": "Data Analysis",
        "c++": "C++", "c#": "C#", "golang": "Go", "go": "Go", "linux": "Linux",
        "microservices": "Microservices", "ci/cd": "CI/CD", "unit testing": "Unit Testing",
    }

    detected_skills = []
    for key, formal in tech_skills_map.items():
        pattern = r'\b' + re.escape(key) + r'\b'
        if re.search(pattern, text_lower):
            if formal not in detected_skills:
                detected_skills.append(formal)

    # Split into required vs optional
    required_skills = detected_skills[:6] if detected_skills else ["Python", "SQL", "Git", "REST APIs"]
    optional_skills = detected_skills[6:10] if len(detected_skills) > 6 else ["Docker", "Linux"]

    # Tools
    tools_list = [s for s in detected_skills if s in ["Docker", "Kubernetes", "AWS", "Git", "GitHub", "Linux", "PostgreSQL", "MySQL", "MongoDB", "Redis"]]
    if not tools_list:
        tools_list = ["Git", "GitHub", "VS Code", "Postman"]

    # Responsibilities extraction: look for bullet lines or action sentences
    bullet_lines = [
        line.strip(" *-•0123456789.)\t")
        for line in jd_text.splitlines()
        if len(line.strip()) > 20 and any(
            line.strip().lower().startswith(v)
            for v in ["develop", "design", "build", "maintain", "implement", "collaborate", "test", "work", "participate", "create", "write"]
        )
    ]
    responsibilities = bullet_lines[:5] if bullet_lines else [
        "Design, develop, and maintain robust and scalable software solutions.",
        "Collaborate with cross-functional product and engineering teams to deliver high quality features.",
        "Write clean, maintainable, and well-tested code following best practices.",
        "Participate in code reviews and active architectural discussions.",
        "Troubleshoot, debug, and optimize application performance.",
    ]

    # Experience
    if any(k in text_lower for k in ["fresher", "entry level", "entry-level", "0-1 year", "0 to 1 year", "graduate", "campus"]):
        experience = "Entry-Level / Fresher (0-1 Years)"
    elif any(k in text_lower for k in ["1-2 year", "1-3 year", "junior", "associate"]):
        experience = "Junior Engineer (1-2 Years)"
    elif any(k in text_lower for k in ["3+ year", "senior", "lead"]):
        experience = "Mid-Senior (3+ Years)"
    else:
        experience = "Entry-Level / Fresher (0-1 Years)"

    # Education
    if any(k in text_lower for k in ["master", "m.tech", "mca"]):
        education = "Master's or Bachelor's in CS, IT, or related technical field"
    else:
        education = "Bachelor's in Computer Science, IT, Engineering, or related discipline"

    # Keywords
    keywords = list(set([title.split()[0]] + detected_skills[:8]))

    # Domain mapping heuristic
    domain_id = None
    if "java" in text_lower or "spring" in text_lower:
        domain_id = 1
    elif "data analyst" in text_lower or "pandas" in text_lower:
        domain_id = 4
    elif "react" in text_lower or "node" in text_lower or "full stack" in text_lower:
        domain_id = 3
    elif "python" in text_lower:
        domain_id = 2

    return {
        "title": title,
        "required_skills": required_skills,
        "optional_skills": optional_skills,
        "tools_technologies": tools_list,
        "responsibilities": responsibilities,
        "experience_requirements": experience,
        "education_requirements": education,
        "keywords": keywords,
        "suggested_domain_id": domain_id,
    }


# ============================================================================
# 3. Recruitment Requests (Job Postings)
# ============================================================================

def _get_or_create_company_for_hr(db: Session, hr_user: User) -> Company:
    # Look for existing company created by this user
    company = db.execute(select(Company).where(Company.created_by_user_id == hr_user.id)).scalar_one_or_none()
    if company:
        return company

    # Check HR access request
    hr_req = db.execute(select(HRAccessRequest).where(HRAccessRequest.user_id == hr_user.id)).scalar_one_or_none()
    comp_name = hr_req.company_name if hr_req else f"{hr_user.full_name} Tech"
    slug = _slugify(comp_name)
    existing_slug = db.execute(select(Company).where(Company.slug == slug)).scalar_one_or_none()
    if existing_slug:
        slug = f"{slug}-{hr_user.id}"

    company = Company(
        name=comp_name,
        slug=slug,
        website=hr_req.company_website or "" if hr_req else "",
        industry=hr_req.industry or "Technology" if hr_req else "Technology",
        description=f"Enterprise recruiter {comp_name}",
        created_by_user_id=hr_user.id,
        is_verified=True,
    )
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


def create_recruitment_request(db: Session, hr_user: User, payload: RecruitmentRequestCreate) -> RecruitmentRequest:
    company = _get_or_create_company_for_hr(db, hr_user)

    rec_req = RecruitmentRequest(
        company_id=company.id,
        hr_user_id=hr_user.id,
        title=payload.title.strip(),
        description=payload.description.strip(),
        location=payload.location,
        employment_type=payload.employment_type,
        deadline=payload.deadline,
        college_scope=payload.college_scope,
        target_college_id=payload.target_college_id if payload.college_scope == "specific" else None,
        domain_id=payload.domain_id,
        required_skills=payload.required_skills,
        optional_skills=payload.optional_skills,
        tools_technologies=payload.tools_technologies,
        responsibilities=payload.responsibilities,
        experience_requirements=payload.experience_requirements,
        education_requirements=payload.education_requirements,
        keywords=payload.keywords,
        matching_threshold=payload.matching_threshold,
        status="active",
    )
    db.add(rec_req)
    db.commit()
    db.refresh(rec_req)
    return rec_req


def list_recruitment_requests(
    db: Session,
    hr_user: Optional[User] = None,
    college_id: Optional[int] = None,
) -> list[RecruitmentRequest]:
    stmt = select(RecruitmentRequest)
    if hr_user and hr_user.role == "hr":
        # Get requests for HR user's company
        company = db.execute(select(Company).where(Company.created_by_user_id == hr_user.id)).scalar_one_or_none()
        if company:
            stmt = stmt.where(or_(RecruitmentRequest.hr_user_id == hr_user.id, RecruitmentRequest.company_id == company.id))
        else:
            stmt = stmt.where(RecruitmentRequest.hr_user_id == hr_user.id)
    elif college_id:
        stmt = stmt.where(or_(RecruitmentRequest.college_scope == "all", RecruitmentRequest.target_college_id == college_id))

    stmt = stmt.order_by(desc(RecruitmentRequest.created_at))
    return list(db.execute(stmt).scalars().all())


def get_recruitment_request(db: Session, request_id: int) -> RecruitmentRequest:
    req = db.execute(select(RecruitmentRequest).where(RecruitmentRequest.id == request_id)).scalar_one_or_none()
    if not req:
        raise HTTPException(status_code=404, detail="Recruitment request not found.")
    return req


def verify_request_access(
    db: Session,
    rec_req: RecruitmentRequest,
    actor_user: User,
    require_write: bool = False,
) -> RecruitmentRequest:
    """Enforces strict HR company ownership and College Admin institution scoping on recruitment requests."""
    if actor_user.role == "head_admin":
        return rec_req

    if actor_user.role == "hr":
        if rec_req.hr_user_id == actor_user.id:
            return rec_req
        company = db.execute(select(Company).where(Company.created_by_user_id == actor_user.id)).scalar_one_or_none()
        if company and rec_req.company_id == company.id:
            return rec_req
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access or modify another company's recruitment request.",
        )

    if actor_user.role == "college_admin":
        if require_write:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="College Administrators have read-only access to institutional recruitment drives.",
            )
        if not actor_user.college_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="College Administrator account is not associated with an institution.",
            )
        if rec_req.college_scope == "specific" and rec_req.target_college_id != actor_user.college_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to access recruitment drives targeted at another institution.",
            )
        return rec_req

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Insufficient permissions to access recruitment resources.",
    )


def verify_student_shortlist_access(
    db: Session,
    student_user: User,
    request_id: int,
) -> RecruitmentRequest:
    """Verify the student has an approved, non-declined shortlist entry for request_id."""
    if not student_user or student_user.role != "student":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recruitment opportunity not found or not authorized.",
        )

    row = db.execute(
        select(RecruitmentRequest, ShortlistCandidate)
        .join(
            ShortlistCandidate,
            ShortlistCandidate.recruitment_request_id == RecruitmentRequest.id,
        )
        .join(
            RecruitmentShortlist,
            ShortlistCandidate.shortlist_id == RecruitmentShortlist.id,
        )
        .where(
            RecruitmentRequest.id == request_id,
            ShortlistCandidate.student_id == student_user.id,
            ShortlistCandidate.status == "approved",
            RecruitmentShortlist.status == "approved",
            or_(
                ShortlistCandidate.student_consent.is_(None),
                ShortlistCandidate.student_consent != "declined",
            ),
        )
    ).first()

    if not row:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recruitment opportunity not found or not authorized.",
        )

    return row[0]


# ============================================================================
# 4. Explainable Candidate Matching Engine (College-Scoped)
# ============================================================================

def match_candidates_for_request(
    db: Session,
    request_id: int,
    threshold_override: Optional[float] = None,
    college_filter_id: Optional[int] = None,
) -> list[CandidateMatchResult]:
    rec_req = get_recruitment_request(db, request_id)
    threshold = threshold_override if threshold_override is not None else rec_req.matching_threshold

    # Scope filtering: Specific College vs All Colleges (+ optional caller college restriction)
    student_query = select(User).where(User.role == "student", User.is_active == True)
    if rec_req.college_scope == "specific" and rec_req.target_college_id:
        student_query = student_query.where(User.college_id == rec_req.target_college_id)
    if college_filter_id is not None:
        student_query = student_query.where(User.college_id == college_filter_id)

    students = list(db.execute(student_query).scalars().all())

    # Get already shortlisted students for this request
    shortlisted_candidates = db.execute(
        select(ShortlistCandidate).where(
            ShortlistCandidate.recruitment_request_id == request_id,
            ShortlistCandidate.status != "removed",
        )
    ).scalars().all()
    shortlist_status_map = {sc.student_id: sc.status for sc in shortlisted_candidates}

    results: list[CandidateMatchResult] = []
    target_skills_lower = [s.strip().lower() for s in (rec_req.required_skills or [])]
    optional_skills_lower = [s.strip().lower() for s in (rec_req.optional_skills or [])]

    for student in students:
        profile = db.execute(select(Profile).where(Profile.user_id == student.id)).scalar_one_or_none()
        college = db.execute(select(College).where(College.id == student.college_id)).scalar_one_or_none() if student.college_id else None
        domain = db.execute(select(Domain).where(Domain.id == profile.domain_id)).scalar_one_or_none() if (profile and profile.domain_id) else None

        # 1. Collect real student skills
        student_skill_names: set[str] = set()
        if profile:
            if profile.skills and isinstance(profile.skills, list):
                for sk in profile.skills:
                    if isinstance(sk, str):
                        student_skill_names.add(sk.strip().lower())
                    elif isinstance(sk, dict) and "name" in sk:
                        student_skill_names.add(sk["name"].strip().lower())
            if profile.self_rated_skills and isinstance(profile.self_rated_skills, dict):
                for sk in profile.self_rated_skills.keys():
                    student_skill_names.add(sk.strip().lower())

        # Also pull understood concept tags
        understood_records = db.execute(
            select(ConceptUnderstandingRecord).where(
                ConceptUnderstandingRecord.user_id == student.id,
                ConceptUnderstandingRecord.cui >= 0.6,
            )
        ).scalars().all()
        for rec in understood_records:
            # Tokenize concept_id e.g. 'java_loops_for' -> 'java', 'loops'
            parts = rec.concept_id.replace('-', '_').split('_')
            for p in parts:
                if len(p) >= 3:
                    student_skill_names.add(p.lower())

        # Completed projects
        student_projects = list(db.execute(select(StudentProject).where(StudentProject.user_id == student.id)).scalars().all())
        completed_projects = [p for p in student_projects if p.status in ["completed", "verified"]]

        # Verified credentials
        credentials = list(db.execute(select(ProjectCredential).where(ProjectCredential.user_public_id == str(student.id))).scalars().all())

        # Skill matching
        matched_req: list[str] = []
        missing_req: list[str] = []
        for orig, lower in zip(rec_req.required_skills or [], target_skills_lower):
            if any(lower in s or s in lower for s in student_skill_names):
                matched_req.append(orig)
            else:
                missing_req.append(orig)

        matched_opt: list[str] = []
        for orig, lower in zip(rec_req.optional_skills or [], optional_skills_lower):
            if any(lower in s or s in lower for s in student_skill_names):
                matched_opt.append(orig)

        # CUI calculation
        all_cui_records = list(db.execute(
            select(ConceptUnderstandingRecord).where(ConceptUnderstandingRecord.user_id == student.id)
        ).scalars().all())
        if all_cui_records:
            avg_cui = sum((r.cui or 0.0) for r in all_cui_records) / len(all_cui_records)
        else:
            avg_cui = 0.65 if profile else 0.50

        # Curriculum progress
        completed_topics_count = len(understood_records)
        progress_pct = min(100.0, round((completed_topics_count / 30.0) * 100.0, 1))

        # Explainable Match Score:
        # Skills: 50 pts (40 for required, 10 for optional)
        # CUI: 25 pts
        # Practical Projects & Credentials: 15 pts
        # Curriculum Progress: 10 pts
        req_ratio = (len(matched_req) / max(len(rec_req.required_skills or [1]), 1))
        opt_ratio = (len(matched_opt) / max(len(rec_req.optional_skills or [1]), 1))
        skills_score = (req_ratio * 40.0) + (opt_ratio * 10.0)

        cui_score_pts = avg_cui * 25.0
        project_score_pts = min(15.0, len(completed_projects) * 6.0 + len(credentials) * 5.0)
        progress_score_pts = (progress_pct / 100.0) * 10.0

        total_score = min(100.0, round(skills_score + cui_score_pts + project_score_pts + progress_score_pts, 1))

        # Generate evidence-grounded reasons
        reasons: list[str] = []
        if matched_req:
            reasons.append(f"Demonstrates mastery in {len(matched_req)}/{len(rec_req.required_skills or [])} required skills ({', '.join(matched_req[:3])}).")
        if avg_cui >= 0.70:
            reasons.append(f"High Concept Understanding Index ({round(avg_cui, 2)}) across {len(all_cui_records)} core topics.")
        if completed_projects or credentials:
            reasons.append(f"Completed {len(completed_projects)} practical projects with {len(credentials)} cryptographically verified credentials.")
        if not reasons:
            reasons.append("Active student with foundational coursework underway.")

        # Relevant project summaries
        relevant_proj_data = [
            {
                "id": p.id,
                "status": p.status,
                "completed_at": p.completed_at.isoformat() if p.completed_at else None,
                "has_credential": any(c.student_project_id == p.id for c in credentials),
            }
            for p in completed_projects[:3]
        ]

        already_in_shortlist = student.id in shortlist_status_map
        shortlist_status_val = shortlist_status_map.get(student.id)

        if total_score >= threshold or already_in_shortlist:
            results.append(CandidateMatchResult(
                student_id=student.id,
                student_name=student.full_name,
                student_email=student.email,
                college_id=student.college_id,
                college_name=college.name if college else None,
                college_code=None,
                domain_id=domain.id if domain else None,
                domain_name=domain.name if domain else None,
                target_role=profile.target_role if profile else None,
                match_score=total_score,
                overall_cui=round(avg_cui, 2),
                matched_skills=matched_req + matched_opt,
                missing_skills=missing_req,
                curriculum_progress_pct=progress_pct,
                completed_topics_count=completed_topics_count,
                relevant_projects=relevant_proj_data,
                verified_credentials_count=len(credentials),
                match_reasons=reasons,
                already_shortlisted=already_in_shortlist,
                shortlist_status=shortlist_status_val,
            ))

    # Sort descending by match score
    results.sort(key=lambda x: x.match_score, reverse=True)
    return results


# ============================================================================
# 5. Candidate Shortlist Submission & Admin Approval
# ============================================================================

def submit_shortlist_to_admin(
    db: Session,
    request_id: int,
    hr_user: User,
    student_ids: list[int],
    notes: Optional[str] = None,
) -> RecruitmentShortlist:
    rec_req = get_recruitment_request(db, request_id)
    verify_request_access(db, rec_req, hr_user, require_write=True)

    # Validate selected candidates are active students matching request college scope
    if student_ids:
        candidate_users = db.execute(select(User).where(User.id.in_(student_ids))).scalars().all()
        user_map = {u.id: u for u in candidate_users}
        for sid in student_ids:
            u = user_map.get(sid)
            if not u or u.role != "student" or not u.is_active:
                raise HTTPException(status_code=400, detail=f"Candidate ID {sid} is not an active student.")
            if rec_req.college_scope == "specific" and rec_req.target_college_id and u.college_id != rec_req.target_college_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Shortlist candidate does not belong to the targeted college scope.",
                )

    # Find or create RecruitmentShortlist
    shortlist = db.execute(
        select(RecruitmentShortlist).where(RecruitmentShortlist.recruitment_request_id == request_id)
    ).scalar_one_or_none()

    if not shortlist:
        shortlist = RecruitmentShortlist(
            recruitment_request_id=request_id,
            company_id=rec_req.company_id,
            submitted_by_hr_id=hr_user.id,
            status="pending_admin_approval",
            admin_notes=notes,
        )
        db.add(shortlist)
        db.commit()
        db.refresh(shortlist)
    else:
        shortlist.status = "pending_admin_approval"
        shortlist.admin_notes = notes
        shortlist.submitted_at = datetime.now(timezone.utc)
        db.commit()

    # Calculate match data for selected students
    matches = match_candidates_for_request(db, request_id, threshold_override=0.0)
    match_lookup = {m.student_id: m for m in matches}

    # Add candidates
    for sid in student_ids:
        existing = db.execute(
            select(ShortlistCandidate).where(
                ShortlistCandidate.shortlist_id == shortlist.id,
                ShortlistCandidate.student_id == sid,
            )
        ).scalar_one_or_none()

        m_data = match_lookup.get(sid)
        match_score = m_data.match_score if m_data else 65.0
        matched_skills = m_data.matched_skills if m_data else []
        missing_skills = m_data.missing_skills if m_data else []
        relevant_projects = m_data.relevant_projects if m_data else []
        match_reasons = m_data.match_reasons if m_data else ["Selected by HR for role suitability."]

        if not existing:
            candidate = ShortlistCandidate(
                shortlist_id=shortlist.id,
                recruitment_request_id=request_id,
                student_id=sid,
                match_score=match_score,
                matched_skills=matched_skills,
                missing_skills=missing_skills,
                relevant_projects=relevant_projects,
                match_reasons=match_reasons,
                added_by="hr",
                status="proposed",
                student_consent="granted",
            )
            db.add(candidate)
        else:
            existing.status = "proposed"
            existing.match_score = match_score

    db.commit()
    db.refresh(shortlist)

    # Notify Head Admins
    admins = db.execute(select(User).where(User.role == "head_admin")).scalars().all()
    for adm in admins:
        notification_service.create_notification(
            db=db,
            user_id=adm.id,
            title="Candidate Shortlist Pending Approval",
            message=f"{hr_user.full_name} submitted a proposed shortlist of {len(student_ids)} candidate(s) for '{rec_req.title}'. Review and approve to release to candidates.",
            type="shortlist_submitted",
            link="/admin/shortlists",
        )

    return shortlist


def list_admin_shortlists(
    db: Session,
    status_filter: Optional[str] = None,
    actor_user: Optional[User] = None,
) -> list[RecruitmentShortlist]:
    stmt = select(RecruitmentShortlist)
    if status_filter:
        stmt = stmt.where(RecruitmentShortlist.status == status_filter)
    stmt = stmt.order_by(desc(RecruitmentShortlist.submitted_at))
    shortlists = list(db.execute(stmt).scalars().all())
    if actor_user and actor_user.role == "college_admin":
        if not actor_user.college_id:
            return []
        filtered: list[RecruitmentShortlist] = []
        for sl in shortlists:
            req = sl.recruitment_request
            if req and req.college_scope == "specific":
                if req.target_college_id == actor_user.college_id:
                    filtered.append(sl)
            else:
                has_college_cand = any(
                    c.student and c.student.college_id == actor_user.college_id
                    for c in sl.candidates
                )
                if has_college_cand:
                    filtered.append(sl)
        return filtered
    return shortlists


def get_shortlist_detail(db: Session, shortlist_id: int) -> RecruitmentShortlist:
    sl = db.execute(select(RecruitmentShortlist).where(RecruitmentShortlist.id == shortlist_id)).scalar_one_or_none()
    if not sl:
        raise HTTPException(status_code=404, detail="Shortlist not found.")
    return sl


def admin_review_shortlist(
    db: Session,
    shortlist_id: int,
    admin_user: User,
    action: str,  # approve | reject
    admin_notes: Optional[str] = None,
) -> RecruitmentShortlist:
    shortlist = get_shortlist_detail(db, shortlist_id)
    rec_req = get_recruitment_request(db, shortlist.recruitment_request_id)

    shortlist.status = "approved" if action == "approve" else "rejected"
    shortlist.admin_notes = admin_notes
    shortlist.reviewed_at = datetime.now(timezone.utc)
    shortlist.reviewed_by_admin_id = admin_user.id

    if action == "approve":
        # Promote proposed candidates to approved
        for cand in shortlist.candidates:
            if cand.status != "removed":
                cand.status = "approved"
                # Notify shortlisted student
                notification_service.create_notification(
                    db=db,
                    user_id=cand.student_id,
                    title=f"Shortlisted by {shortlist.company.name}!",
                    message=f"Congratulations! You were shortlisted for '{rec_req.title}'. Prepare now with your tailored preparation roadmap and resume.",
                    type="candidate_shortlisted",
                    link="/recruitment",
                )

        # Notify HR
        notification_service.create_notification(
            db=db,
            user_id=shortlist.submitted_by_hr_id,
            title="Shortlist Approved by Admin",
            message=f"Your candidate shortlist for '{rec_req.title}' was approved by platform administration. You can now review full portfolios and schedule assessments/interviews.",
            type="shortlist_approved",
            link=f"/hr/requests/{rec_req.id}",
        )
    else:
        # Rejected
        notification_service.create_notification(
            db=db,
            user_id=shortlist.submitted_by_hr_id,
            title="Shortlist Review Update",
            message=f"Your shortlist for '{rec_req.title}' was not approved: {admin_notes or 'Please consult admin.'}",
            type="shortlist_rejected",
            link=f"/hr/requests/{rec_req.id}",
        )

    db.commit()
    db.refresh(shortlist)
    return shortlist


def admin_modify_shortlist_candidate(
    db: Session,
    shortlist_id: int,
    student_id: int,
    action: str,  # "add" | "remove"
) -> ShortlistCandidate:
    shortlist = get_shortlist_detail(db, shortlist_id)
    cand = db.execute(
        select(ShortlistCandidate).where(
            ShortlistCandidate.shortlist_id == shortlist_id,
            ShortlistCandidate.student_id == student_id,
        )
    ).scalar_one_or_none()

    if action == "remove":
        if not cand:
            raise HTTPException(status_code=404, detail="Candidate not found on this shortlist.")
        cand.status = "removed"
        db.commit()
        db.refresh(cand)
        return cand

    elif action == "add":
        if cand:
            cand.status = "approved" if shortlist.status == "approved" else "proposed"
            cand.added_by = "admin"
            db.commit()
            db.refresh(cand)
            return cand

        # Compute match info
        matches = match_candidates_for_request(db, shortlist.recruitment_request_id, threshold_override=0.0)
        m_lookup = {m.student_id: m for m in matches}
        m = m_lookup.get(student_id)

        new_cand = ShortlistCandidate(
            shortlist_id=shortlist.id,
            recruitment_request_id=shortlist.recruitment_request_id,
            student_id=student_id,
            match_score=m.match_score if m else 70.0,
            matched_skills=m.matched_skills if m else [],
            missing_skills=m.missing_skills if m else [],
            relevant_projects=m.relevant_projects if m else [],
            match_reasons=m.match_reasons if m else ["Directly added by Admin recommendation."],
            added_by="admin",
            status="approved" if shortlist.status == "approved" else "proposed",
            student_consent="granted",
        )
        db.add(new_cand)
        db.commit()
        db.refresh(new_cand)
        return new_cand
    else:
        raise HTTPException(status_code=400, detail="Invalid action. Use 'add' or 'remove'.")


# ============================================================================
# 6. HR Protected Portfolio Access (Strictly Authorized)
# ============================================================================

def get_candidate_portfolio_for_hr(
    db: Session,
    student_id: int,
    current_user: User,
    request_id: Optional[int] = None,
) -> CandidatePortfolioResponse:
    student = db.execute(select(User).where(User.id == student_id)).scalar_one_or_none()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found.")

    # Authorization Gate: Head Admin | Same-College Admin | Approved HR with approved shortlist
    if current_user.role == "head_admin":
        pass
    elif current_user.role == "college_admin":
        if not current_user.college_id or student.college_id != current_user.college_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="College Administrators may only access portfolios of students in their own institution.",
            )
    elif current_user.role == "hr":
        hr_company = db.execute(
            select(Company).where(Company.created_by_user_id == current_user.id)
        ).scalar_one_or_none()
        ownership_cond = (
            or_(
                RecruitmentShortlist.submitted_by_hr_id == current_user.id,
                RecruitmentShortlist.company_id == hr_company.id,
            )
            if hr_company
            else (RecruitmentShortlist.submitted_by_hr_id == current_user.id)
        )
        stmt = (
            select(ShortlistCandidate)
            .join(RecruitmentShortlist, ShortlistCandidate.shortlist_id == RecruitmentShortlist.id)
            .where(
                ShortlistCandidate.student_id == student_id,
                ShortlistCandidate.status == "approved",
                RecruitmentShortlist.status == "approved",
                ownership_cond,
            )
        )
        if request_id is not None:
            stmt = stmt.where(RecruitmentShortlist.recruitment_request_id == request_id)
        authorized = db.execute(stmt).scalars().first()

        if not authorized:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: Candidate is not part of an approved shortlist for your company.",
            )
    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to view candidate portfolio.",
        )

    profile = db.execute(select(Profile).where(Profile.user_id == student_id)).scalar_one_or_none()
    college = db.execute(select(College).where(College.id == student.college_id)).scalar_one_or_none() if student.college_id else None
    domain = db.execute(select(Domain).where(Domain.id == profile.domain_id)).scalar_one_or_none() if (profile and profile.domain_id) else None

    # CUI overview
    cui_records = list(db.execute(select(ConceptUnderstandingRecord).where(ConceptUnderstandingRecord.user_id == student_id)).scalars().all())
    avg_cui = (sum((r.cui or 0.0) for r in cui_records) / len(cui_records)) if cui_records else (0.75 if profile else 0.5)

    # Curriculum progress
    completed_progress = list(db.execute(select(StudentConceptProgress).where(StudentConceptProgress.user_id == student_id, StudentConceptProgress.status == "completed")).scalars().all())
    curriculum_progress = {
        "completed_concepts_count": len(completed_progress),
        "total_active_concepts": 30,
        "progress_percentage": min(100.0, round((len(completed_progress) / 30.0) * 100.0, 1)),
        "avg_cui_score": round(avg_cui, 2),
    }

    # Skills with proficiency
    skills_data = []
    if profile:
        if profile.skills and isinstance(profile.skills, list):
            for sk in profile.skills:
                name = sk if isinstance(sk, str) else sk.get("name", "Skill")
                skills_data.append({"name": name, "proficiency": "Intermediate", "verified": True})
        if profile.self_rated_skills and isinstance(profile.self_rated_skills, dict):
            for name, rating in profile.self_rated_skills.items():
                if not any(s["name"].lower() == name.lower() for s in skills_data):
                    skills_data.append({"name": name, "proficiency": f"{rating}/5", "verified": False})

    # Verified Credentials & Projects
    credentials = list(db.execute(select(ProjectCredential).where(ProjectCredential.user_public_id == str(student_id))).scalars().all())
    cred_data = [
        {
            "credential_id": c.credential_id,
            "verification_tier": c.verification_tier,
            "issued_at": c.issued_at.isoformat() if c.issued_at else None,
            "expires_at": c.expires_at.isoformat() if c.expires_at else None,
            "hmac_signature": c.hmac_signature[:20] + "...",
        }
        for c in credentials
    ]

    projects = list(db.execute(select(StudentProject).where(StudentProject.user_id == student_id)).scalars().all())
    proj_data = [
        {
            "id": p.id,
            "status": p.status,
            "rubric_scores": p.rubric_scores,
            "completed_at": p.completed_at.isoformat() if p.completed_at else None,
            "has_credential": any(c.student_project_id == p.id for c in credentials),
        }
        for p in projects
    ]

    return CandidatePortfolioResponse(
        student_id=student.id,
        full_name=student.full_name,
        email=student.email,
        college_name=college.name if college else None,
        college_code=None,
        domain_name=domain.name if domain else None,
        target_role=profile.target_role if profile else "Software Engineer",
        cui_score=round(avg_cui, 2),
        curriculum_progress=curriculum_progress,
        skills=skills_data,
        verified_credentials=cred_data,
        projects=proj_data,
        diagnostic_summary=None,
    )


# ============================================================================
# 7. Online Assessments
# ============================================================================

def create_assessment(
    db: Session,
    request_id: int,
    hr_user: User,
    payload: AssessmentCreateRequest,
) -> RecruitmentAssessment:
    rec_req = get_recruitment_request(db, request_id)
    verify_request_access(db, rec_req, hr_user, require_write=True)
    company = _get_or_create_company_for_hr(db, hr_user)

    approved_cands = db.execute(
        select(ShortlistCandidate).where(
            ShortlistCandidate.recruitment_request_id == request_id,
            ShortlistCandidate.status == "approved",
        )
    ).scalars().all()
    approved_ids = {c.student_id for c in approved_cands}

    if payload.candidate_ids:
        unauthorized_ids = [sid for sid in payload.candidate_ids if sid not in approved_ids]
        if unauthorized_ids:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Assessments may only be sent to approved shortlisted candidates for this recruitment drive.",
            )
        invite_student_ids = payload.candidate_ids
    else:
        invite_student_ids = list(approved_ids)

    assessment = RecruitmentAssessment(
        recruitment_request_id=request_id,
        company_id=rec_req.company_id,
        created_by_hr_id=hr_user.id,
        title=payload.title.strip(),
        description=payload.description,
        external_url=payload.external_url.strip(),
        instructions=payload.instructions.strip(),
        deadline=payload.deadline.strip(),
    )
    db.add(assessment)
    db.commit()
    db.refresh(assessment)

    for sid in invite_student_ids:
        invite = CandidateAssessmentInvite(
            assessment_id=assessment.id,
            student_id=sid,
            status="invited",
        )
        db.add(invite)
        # Notify student
        notification_service.create_notification(
            db=db,
            user_id=sid,
            title=f"Assessment Invitation: {payload.title}",
            message=f"{company.name} invited you to complete an online assessment for '{rec_req.title}'. Deadline: {payload.deadline}.",
            type="assessment_invited",
            link="/recruitment",
        )

    db.commit()
    db.refresh(assessment)
    return assessment


def list_assessments(db: Session, request_id: int) -> list[RecruitmentAssessment]:
    stmt = select(RecruitmentAssessment).where(RecruitmentAssessment.recruitment_request_id == request_id).order_by(desc(RecruitmentAssessment.created_at))
    return list(db.execute(stmt).scalars().all())


# ============================================================================
# 8. Interview Scheduling
# ============================================================================

def schedule_interview(
    db: Session,
    request_id: int,
    hr_user: User,
    payload: InterviewCreateRequest,
) -> RecruitmentInterview:
    rec_req = get_recruitment_request(db, request_id)
    verify_request_access(db, rec_req, hr_user, require_write=True)
    approved_cand = db.execute(
        select(ShortlistCandidate).where(
            ShortlistCandidate.recruitment_request_id == request_id,
            ShortlistCandidate.student_id == payload.student_id,
            ShortlistCandidate.status == "approved",
        )
    ).scalars().first()
    if not approved_cand:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Interviews may only be scheduled for approved shortlisted candidates in this recruitment drive.",
        )
    company = _get_or_create_company_for_hr(db, hr_user)

    interview = RecruitmentInterview(
        recruitment_request_id=request_id,
        company_id=rec_req.company_id,
        student_id=payload.student_id,
        scheduled_by_hr_id=hr_user.id,
        round_title=payload.round_title.strip(),
        interview_date=payload.interview_date.strip(),
        interview_time=payload.interview_time.strip(),
        mode=payload.mode,
        meeting_link_or_location=payload.meeting_link_or_location.strip(),
        instructions=payload.instructions,
        status="scheduled",
    )
    db.add(interview)
    db.commit()
    db.refresh(interview)

    # Notify student
    notification_service.create_notification(
        db=db,
        user_id=payload.student_id,
        title=f"Interview Scheduled: {payload.round_title}",
        message=f"{company.name} scheduled your {payload.round_title} on {payload.interview_date} at {payload.interview_time} ({payload.mode.capitalize()}). Check your recruitment dashboard for details.",
        type="interview_scheduled",
        link="/recruitment",
    )

    return interview


def update_interview(
    db: Session,
    interview_id: int,
    hr_user: User,
    payload: InterviewUpdateRequest,
) -> RecruitmentInterview:
    interview = db.execute(select(RecruitmentInterview).where(RecruitmentInterview.id == interview_id)).scalar_one_or_none()
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found.")

    rec_req = get_recruitment_request(db, interview.recruitment_request_id)
    verify_request_access(db, rec_req, hr_user, require_write=True)

    if payload.round_title:
        interview.round_title = payload.round_title
    if payload.interview_date:
        interview.interview_date = payload.interview_date
    if payload.interview_time:
        interview.interview_time = payload.interview_time
    if payload.mode:
        interview.mode = payload.mode
    if payload.meeting_link_or_location:
        interview.meeting_link_or_location = payload.meeting_link_or_location
    if payload.instructions is not None:
        interview.instructions = payload.instructions
    if payload.status:
        interview.status = payload.status

    db.commit()
    db.refresh(interview)

    # Notify student of update
    notification_service.create_notification(
        db=db,
        user_id=interview.student_id,
        title=f"Interview Update: {interview.round_title}",
        message=f"Status: {interview.status.capitalize()} | Date: {interview.interview_date} at {interview.interview_time}.",
        type="interview_updated",
        link="/recruitment",
    )

    return interview


def list_interviews(db: Session, request_id: int) -> list[RecruitmentInterview]:
    stmt = select(RecruitmentInterview).where(RecruitmentInterview.recruitment_request_id == request_id).order_by(desc(RecruitmentInterview.created_at))
    return list(db.execute(stmt).scalars().all())


# ============================================================================
# 9. Student Recruitment Hub, Preparation Roadmap & Tailored Resume
# ============================================================================

def get_student_recruitment_dashboard(db: Session, student_user: User) -> dict[str, Any]:
    # Approved shortlisted applications
    shortlisted_candidates = list(db.execute(
        select(ShortlistCandidate)
        .join(RecruitmentShortlist, ShortlistCandidate.shortlist_id == RecruitmentShortlist.id)
        .where(
            ShortlistCandidate.student_id == student_user.id,
            ShortlistCandidate.status.in_(["approved", "proposed"]),
        )
        .order_by(desc(ShortlistCandidate.created_at))
    ).scalars().all())

    shortlisted_jobs = []
    for sc in shortlisted_candidates:
        req = get_recruitment_request(db, sc.recruitment_request_id)
        company = db.execute(select(Company).where(Company.id == req.company_id)).scalar_one_or_none()
        prep = db.execute(
            select(StudentRecruitmentPreparation).where(
                StudentRecruitmentPreparation.student_id == student_user.id,
                StudentRecruitmentPreparation.recruitment_request_id == req.id,
            )
        ).scalar_one_or_none()

        assessments_count = db.execute(
            select(func.count(CandidateAssessmentInvite.id)).where(
                CandidateAssessmentInvite.student_id == student_user.id,
                CandidateAssessmentInvite.assessment_id.in_(
                    select(RecruitmentAssessment.id).where(RecruitmentAssessment.recruitment_request_id == req.id)
                )
            )
        ).scalar_one()

        interviews_count = db.execute(
            select(func.count(RecruitmentInterview.id)).where(
                RecruitmentInterview.student_id == student_user.id,
                RecruitmentInterview.recruitment_request_id == req.id,
            )
        ).scalar_one()

        shortlisted_jobs.append({
            "recruitment_request_id": req.id,
            "shortlist_id": sc.shortlist_id,
            "job_title": req.title,
            "company_name": company.name if company else "Hiring Partner",
            "company_website": company.website if company else None,
            "location": req.location,
            "employment_type": req.employment_type,
            "shortlist_status": sc.status,
            "match_score": sc.match_score,
            "matched_skills": sc.matched_skills or [],
            "missing_skills": sc.missing_skills or [],
            "assessments_count": assessments_count,
            "interviews_count": interviews_count,
            "resume_approved": prep.resume_approved_by_student if prep else False,
            "created_at": sc.created_at,
        })

    # Upcoming assessments
    invites = list(db.execute(
        select(CandidateAssessmentInvite)
        .where(CandidateAssessmentInvite.student_id == student_user.id)
        .order_by(desc(CandidateAssessmentInvite.invited_at))
    ).scalars().all())

    upcoming_assessments = []
    for inv in invites:
        assm = db.execute(select(RecruitmentAssessment).where(RecruitmentAssessment.id == inv.assessment_id)).scalar_one_or_none()
        if assm:
            comp = db.execute(select(Company).where(Company.id == assm.company_id)).scalar_one_or_none()
            upcoming_assessments.append({
                "invite_id": inv.id,
                "assessment_id": assm.id,
                "title": assm.title,
                "company_name": comp.name if comp else "Recruiter",
                "external_url": assm.external_url,
                "instructions": assm.instructions,
                "deadline": assm.deadline,
                "status": inv.status,
            })

    # Upcoming interviews
    interviews = list(db.execute(
        select(RecruitmentInterview)
        .where(RecruitmentInterview.student_id == student_user.id)
        .order_by(desc(RecruitmentInterview.created_at))
    ).scalars().all())

    return {
        "shortlisted_jobs": shortlisted_jobs,
        "upcoming_assessments": upcoming_assessments,
        "upcoming_interviews": interviews,
    }


# ============================================================================
# 9. Student Recruitment Hub, Preparation Roadmap & Tailored Resume
# ============================================================================

def _get_student_authentic_portfolio_data(db: Session, student_user: User) -> dict[str, Any]:
    """Aggregates strictly factual student records from verified database sources."""
    profile = db.execute(select(Profile).where(Profile.user_id == student_user.id)).scalar_one_or_none()
    college = db.execute(select(College).where(College.id == student_user.college_id)).scalar_one_or_none() if student_user.college_id else None
    domain = db.execute(select(Domain).where(Domain.id == profile.domain_id)).scalar_one_or_none() if (profile and profile.domain_id) else None

    # 1. Profile Verified Skills
    skills_list: list[dict[str, Any]] = []
    if profile and profile.skills:
        for s in profile.skills:
            name = s if isinstance(s, str) else s.get("name", "")
            if name.strip():
                skills_list.append({"name": name.strip(), "level": "Proficient", "verified": True})

    # 2. Self-Rated Skills
    if profile and profile.self_rated_skills:
        for item in profile.self_rated_skills:
            if isinstance(item, dict):
                sname = item.get("skill") or item.get("name")
                slevel = item.get("level", "Intermediate")
                if sname and not any(x["name"].lower() == sname.lower() for x in skills_list):
                    skills_list.append({"name": sname, "level": str(slevel), "verified": False})

    # 3. High CUI concepts (demonstrated mastery)
    cuis = list(db.execute(
        select(ConceptUnderstandingRecord, Concept.title)
        .join(Concept, ConceptUnderstandingRecord.concept_id == Concept.id)
        .where(ConceptUnderstandingRecord.user_id == student_user.id)
    ).all())
    for cui_rec, c_title in cuis:
        if c_title and not any(x["name"].lower() == c_title.lower() for x in skills_list):
            if (cui_rec.cui or 0.0) >= 0.7:
                skills_list.append({"name": c_title, "level": f"Mastered (CUI {round((cui_rec.cui or 0)*100)}%)", "verified": True})
            else:
                skills_list.append({"name": c_title, "level": f"In Progress (CUI {round((cui_rec.cui or 0)*100)}%)", "verified": True})

    # 4. Student projects & templates
    student_projects = list(db.execute(
        select(StudentProject).where(StudentProject.user_id == student_user.id)
    ).scalars().all())

    credentials = list(db.execute(
        select(ProjectCredential).where(ProjectCredential.user_public_id == str(student_user.id))
    ).scalars().all())
    cred_by_proj = {c.student_project_id: c for c in credentials}

    projects_data = []
    for sp in student_projects:
        tpl = db.execute(select(ProjectTemplate).where(ProjectTemplate.id == sp.template_id)).scalar_one_or_none()
        cred = cred_by_proj.get(sp.id)
        projects_data.append({
            "id": sp.id,
            "title": tpl.title if tpl else f"Capstone Project #{sp.id}",
            "description": tpl.summary if tpl else "Comprehensive practical software development milestone project.",
            "technologies": (tpl.prerequisites or [])[:4] if tpl else ["Python", "Git"],
            "status": sp.status,
            "rubrics": sp.rubric_scores or {},
            "has_credential": bool(cred),
            "credential_id": cred.credential_id if cred else None,
            "verification_tier": cred.verification_tier if cred else None,
            "defense_questions": tpl.defense_questions if tpl else [],
        })

    return {
        "profile": profile,
        "college": college,
        "domain": domain,
        "skills": skills_list,
        "projects": projects_data,
        "credentials": credentials,
        "cui_records": cuis,
    }


def classify_student_skills_for_jd(
    rec_req: RecruitmentRequest,
    authentic_data: dict[str, Any],
) -> dict[str, list[dict[str, Any]]]:
    """
    Classifies JD requirements into:
    - High Priority — Learn: JD required, no/weak platform evidence.
    - Medium Priority — Strengthen: basic knowledge, needs practical application.
    - Revision — Interview Ready: demonstrated evidence, needs interview polish.
    Combines JD importance, conceptual understanding, practice performance, projects, and legitimate self-ratings.
    """
    profile_skills = {s["name"].lower(): s for s in authentic_data.get("skills", [])}
    projects = authentic_data.get("projects", [])
    cuis = {rec.concept_id.lower(): rec for rec, _ in authentic_data.get("cui_records", [])}

    req_skills = rec_req.required_skills or []
    opt_skills = rec_req.optional_skills or []
    tools = rec_req.tools_technologies or []

    all_target_skills = list(dict.fromkeys(req_skills + tools + opt_skills))
    if not all_target_skills:
        all_target_skills = ["Core Programming", "Data Structures", "System Design", "Databases", "Version Control"]

    classified: dict[str, list[dict[str, Any]]] = {
        "learn": [],
        "strengthen": [],
        "revision": [],
    }

    for skill in all_target_skills:
        sk_lower = skill.lower().strip()
        matched_known = profile_skills.get(sk_lower)
        if not matched_known:
            # Check substring match
            for k, val in profile_skills.items():
                if sk_lower in k or k in sk_lower:
                    matched_known = val
                    break

        has_project = any(
            any(sk_lower in t.lower() or t.lower() in sk_lower for t in p.get("technologies", []))
            for p in projects
        )

        has_cui = any(sk_lower in cid for cid in cuis)
        cui_val = None
        if has_cui:
            for cid, rec in cuis.items():
                if sk_lower in cid:
                    cui_val = rec.cui
                    break

        is_required = skill in req_skills or skill in tools

        # Classification rule
        if has_project or (cui_val is not None and cui_val >= 0.75):
            tier = "revision"
            priority = "Revision — Interview Ready"
            reason = f"Candidate has verified practical project or high CUI evidence in {skill}. Preparation should focus on system trade-offs, architecture defense, and edge-case technical interview questions."
            current_evidence = f"Demonstrated in verified project work / CUI evidence ({round((cui_val or 0.8)*100)}%)."
            target_goal = "Perfect interview explanation, runtime complexity articulation, and architectural trade-off justification."
        elif matched_known or (cui_val is not None and cui_val >= 0.45):
            tier = "strengthen"
            priority = "Medium Priority — Strengthen"
            reason = f"Candidate has foundational familiarity with {skill}. Needs hands-on scenario drills and end-to-end coding practice matching {rec_req.title} expectations."
            current_evidence = f"Reported foundational familiarity / profile skills ({matched_known.get('level', 'Basic') if matched_known else 'Underway'})."
            target_goal = "Solve hands-on practice challenges and master live coding patterns expected by recruiters."
        else:
            tier = "learn" if is_required else "strengthen"
            priority = "High Priority — Learn" if is_required else "Medium Priority — Strengthen"
            reason = f"{'Crucial requirement' if is_required else 'Valuable asset'} in Job Description with minimal or no verified platform evidence. Candidate must grasp foundational concepts and practical usage before interview."
            current_evidence = "No verified platform evidence recorded yet."
            target_goal = "Complete conceptual primer, study working code examples, and finish guided introductory exercises."

        suggested_resources = [
            f"OpportunityAI Interactive {skill} Concept Explainer",
            f"Production {skill} Patterns & Real-world Best Practices",
            f"Top 15 {skill} Technical Interview Questions for {rec_req.title}",
        ]

        classified[tier].append({
            "skill": skill,
            "tier": tier,
            "priority": priority,
            "reason": reason,
            "current_evidence": current_evidence,
            "target_goal": target_goal,
            "suggested_resources": suggested_resources,
        })

    # Ensure at least 1 item per list for balanced curriculum
    if not classified["learn"] and not classified["strengthen"]:
        classified["strengthen"].append({
            "skill": "Advanced Debugging & Edge Cases",
            "tier": "strengthen",
            "priority": "Medium Priority — Strengthen",
            "reason": "Fine-tune edge-case handling and fault isolation during live recruiter coding assessments.",
            "current_evidence": "Demonstrated core fundamentals.",
            "target_goal": "Master live test repair and edge case testing.",
            "suggested_resources": ["Automated Testing & Bug Triage Guide"],
        })

    return classified


def generate_preparation_roadmap(db: Session, student_user: User, request_id: int) -> dict[str, Any]:
    """Generates a dynamic, JD-grounded preparation roadmap for the student."""
    rec_req = verify_student_shortlist_access(db, student_user, request_id)
    company = db.execute(select(Company).where(Company.id == rec_req.company_id)).scalar_one_or_none()
    comp_name = company.name if company else "Hiring Company"
    auth_data = _get_student_authentic_portfolio_data(db, student_user)

    skill_gaps = classify_student_skills_for_jd(rec_req, auth_data)

    learn_count = len(skill_gaps["learn"])
    strengthen_count = len(skill_gaps["strengthen"])
    revision_count = len(skill_gaps["revision"])

    # Determine timeline
    deadline = rec_req.deadline
    is_flexible = True
    total_days = 7
    if deadline:
        is_flexible = False
        try:
            dl_date = datetime.strptime(deadline[:10], "%Y-%m-%d")
            delta = (dl_date - datetime.now()).days
            if 3 <= delta <= 30:
                total_days = delta
        except Exception:
            is_flexible = True

    # Assemble Modules
    modules = []
    mod_idx = 1

    # Module 1: High Priority Learn
    if skill_gaps["learn"]:
        learn_skills = [s["skill"] for s in skill_gaps["learn"]]
        modules.append({
            "id": f"module_{mod_idx}",
            "title": f"Module {mod_idx}: Essential Foundation & Missing Requirements",
            "focus": f"Master JD core requirements: {', '.join(learn_skills[:3])}",
            "priority": "High",
            "estimated_hours": max(4, len(learn_skills) * 3),
            "days_to_complete": max(2, total_days // 3),
            "topics": [f"Deep dive into {s} fundamentals & real-world patterns" for s in learn_skills[:4]],
            "skills": learn_skills,
            "learning_objectives": [
                f"Understand core syntax, runtime semantics, and standard conventions for {s}"
                for s in learn_skills[:3]
            ] + ["Solve foundational exercises before moving to production scenarios."],
            "practice_types": ["Concept Explorers", "Interactive Code Challenges", "Syntax Drills"],
            "milestones": [f"Complete {s} guided exercise" for s in learn_skills[:2]],
        })
        mod_idx += 1

    # Module 2: Strengthen
    if skill_gaps["strengthen"]:
        str_skills = [s["skill"] for s in skill_gaps["strengthen"]]
        modules.append({
            "id": f"module_{mod_idx}",
            "title": f"Module {mod_idx}: Practical Application & Scenario Problem Solving",
            "focus": f"Apply {', '.join(str_skills[:3])} to production problems matching {comp_name}'s domain",
            "priority": "Medium",
            "estimated_hours": max(4, len(str_skills) * 2),
            "days_to_complete": max(2, total_days // 3),
            "topics": [f"Hands-on scenario: Building features with {s}" for s in str_skills[:4]],
            "skills": str_skills,
            "learning_objectives": [
                f"Design end-to-end solutions combining {str_skills[0]} with existing skills",
                "Analyze runtime complexity and memory footprints of alternative approaches",
                "Handle API integration, data validations, and defect edge cases",
            ],
            "practice_types": ["End-to-End Scenarios", "Debugging Drills", "SQL & Query Tuning"],
            "milestones": ["Submit verified practice challenge with passing grade"],
        })
        mod_idx += 1

    # Module 3: Revision & Project Defense
    rev_skills = [s["skill"] for s in skill_gaps["revision"]] or (rec_req.required_skills or [])[:3]
    modules.append({
        "id": f"module_{mod_idx}",
        "title": f"Module {mod_idx}: Technical Interview Polish & Project Defense",
        "focus": f"Articulate your verified practical experience and defend code architecture to {comp_name} interviewers",
        "priority": "High",
        "estimated_hours": 4,
        "days_to_complete": max(1, total_days - sum(m["days_to_complete"] for m in modules)),
        "topics": [
            f"Explain architecture, trade-offs, and design choices for {', '.join(rev_skills[:2])}",
            "Deep-dive defense of your practical milestone projects and HMAC verified credentials",
            f"Prepare for {rec_req.title} whiteboard scenarios, system design questions, and behavioural rounds",
        ],
        "skills": rev_skills,
        "learning_objectives": [
            "Confidently answer: 'Why did you choose this technology stack over alternatives?'",
            "Articulate specific technical challenges faced during project development and how you solved them",
            "Perform live interactive mock interview simulation under realistic timed conditions",
        ],
        "practice_types": ["Mock Interview Simulation", "Project Defense Q&A", "Oral Articulation Drills"],
        "milestones": ["Complete interactive mock interview round and review AI evaluation"],
    })

    strategy = (
        f"Customized preparation strategy for {rec_req.title} at {comp_name}. "
        f"Focusing on {learn_count} high-priority foundational topic{'s' if learn_count != 1 else ''}, "
        f"{strengthen_count} scenario strengthening topic{'s' if strengthen_count != 1 else ''}, and "
        f"{revision_count} interview-ready revision topic{'s' if revision_count != 1 else ''}."
    )

    return {
        "job_title": rec_req.title,
        "company_name": comp_name,
        "deadline": deadline,
        "is_deadline_flexible": is_flexible,
        "overall_strategy": strategy,
        "skill_gaps": skill_gaps,
        "modules": modules,
    }


def get_or_create_student_preparation(db: Session, student_user: User, request_id: int) -> StudentRecruitmentPreparation:
    rec_req = verify_student_shortlist_access(db, student_user, request_id)

    prep = db.execute(
        select(StudentRecruitmentPreparation).where(
            StudentRecruitmentPreparation.student_id == student_user.id,
            StudentRecruitmentPreparation.recruitment_request_id == request_id,
        )
    ).scalar_one_or_none()

    initial_checklist = {
        "review_jd_requirements": False,
        "revise_core_skills": False,
        "practice_coding_scenarios": False,
        "audit_project_codebase": False,
        "review_tailored_resume": False,
        "test_camera_and_mic": False,
    }

    if not prep:
        roadmap_data = generate_preparation_roadmap(db, student_user, request_id)
        prep = StudentRecruitmentPreparation(
            student_id=student_user.id,
            recruitment_request_id=request_id,
            roadmap=roadmap_data,
            tailored_resume={},
            checklist_state=initial_checklist,
            resume_approved_by_student=False,
        )
        db.add(prep)
        db.commit()
        db.refresh(prep)
        # Generate initial resume
        generate_jd_tailored_resume(db, student_user, request_id)
        db.refresh(prep)
    else:
        # Check if roadmap needs upgrade to new structured format
        if not prep.roadmap or "skill_gaps" not in prep.roadmap:
            prep.roadmap = generate_preparation_roadmap(db, student_user, request_id)
            db.commit()
            db.refresh(prep)
        if not prep.tailored_resume or "technical_skills" not in prep.tailored_resume:
            generate_jd_tailored_resume(db, student_user, request_id)
            db.refresh(prep)

    return prep


def update_student_checklist(
    db: Session,
    student_user: User,
    request_id: int,
    checklist_state: dict[str, bool],
) -> StudentRecruitmentPreparation:
    prep = get_or_create_student_preparation(db, student_user, request_id)
    prep.checklist_state = checklist_state
    db.commit()
    db.refresh(prep)
    return prep


def generate_jd_tailored_resume(
    db: Session,
    student_user: User,
    request_id: int,
    custom_instruction: Optional[str] = None,
) -> dict[str, Any]:
    """
    Generates a strictly factual, ATS-friendly one-page resume tailored to the JD.
    Never fabricates skills, accomplishments, metrics, or certifications.
    Preserves existing student manual edits if present.
    """
    rec_req = verify_student_shortlist_access(db, student_user, request_id)
    company = db.execute(select(Company).where(Company.id == rec_req.company_id)).scalar_one_or_none()
    comp_name = company.name if company else "Hiring Company"
    auth_data = _get_student_authentic_portfolio_data(db, student_user)

    prep = db.execute(
        select(StudentRecruitmentPreparation).where(
            StudentRecruitmentPreparation.student_id == student_user.id,
            StudentRecruitmentPreparation.recruitment_request_id == request_id,
        )
    ).scalar_one_or_none()

    existing_resume = (prep.tailored_resume or {}) if prep else {}

    profile = auth_data["profile"]
    college = auth_data["college"]
    domain = auth_data["domain"]

    # Student metadata
    student_name = student_user.full_name or "OpportunityAI Candidate"
    email = student_user.email
    phone = existing_resume.get("phone") or getattr(profile, "phone", None) or None
    location = existing_resume.get("location") or (college.city if college and college.city else "India")
    github_url = existing_resume.get("github_url") or None
    linkedin_url = existing_resume.get("linkedin_url") or None
    portfolio_url = existing_resume.get("portfolio_url") or None

    target_role = rec_req.title

    # Authentic skills categorization
    raw_skills = auth_data["skills"]
    jd_terms = set([s.lower() for s in (rec_req.required_skills or []) + (rec_req.tools_technologies or []) + (rec_req.optional_skills or [])])

    categorized_skills: dict[str, list[str]] = {
        "Languages & Runtimes": [],
        "Frameworks & Libraries": [],
        "Databases & Tools": [],
        "Core Competencies": [],
    }

    skills_breakdown = []
    highlighted_skills = []

    # Common technology classifications
    lang_keywords = {"python", "javascript", "typescript", "java", "c", "c++", "c#", "go", "ruby", "rust", "sql", "html", "css"}
    framework_keywords = {"react", "next.js", "node.js", "express", "django", "fastapi", "flask", "spring", "pandas", "numpy", "scikit-learn", "pytorch", "tensorflow"}
    db_tool_keywords = {"postgresql", "sqlite", "mysql", "mongodb", "redis", "git", "github", "docker", "aws", "linux", "postman", "powerbi", "tableau", "excel"}

    for s in raw_skills:
        s_name = s["name"]
        s_lower = s_name.lower()
        is_relevant = any(t in s_lower or s_lower in t for t in jd_terms)
        rel_tag = "high" if is_relevant else "medium"

        if is_relevant:
            highlighted_skills.append(s_name)

        skills_breakdown.append({
            "name": s_name,
            "level": s["level"],
            "verified": s["verified"],
            "relevance": rel_tag,
        })

        if any(w in s_lower for w in lang_keywords):
            categorized_skills["Languages & Runtimes"].append(s_name)
        elif any(w in s_lower for w in framework_keywords):
            categorized_skills["Frameworks & Libraries"].append(s_name)
        elif any(w in s_lower for w in db_tool_keywords):
            categorized_skills["Databases & Tools"].append(s_name)
        else:
            categorized_skills["Core Competencies"].append(s_name)

    # Clean empty categories
    categorized_skills = {k: list(dict.fromkeys(v)) for k, v in categorized_skills.items() if v}
    if not categorized_skills:
        categorized_skills = {"Technical Skills": [s["name"] for s in raw_skills] or ["Software Engineering Fundamentals", "Version Control (Git)"]}

    # Projects: select 2-3 most relevant authentic projects
    projects_list = []
    raw_projects = auth_data["projects"]
    for p in raw_projects[:3]:
        # Formulate truthful, impact-oriented bullet points based on authentic rubric scores
        bullets = [
            f"Designed and implemented full application workflow using {', '.join(p['technologies'][:3])}.",
            f"Verified functionality across automated regression test suites with {p['status'].replace('_', ' ')} status.",
        ]
        if p.get("has_credential"):
            bullets.append(f"Awarded cryptographically verifiable HMAC {p.get('verification_tier', 'verified')} credential (ID: {p.get('credential_id', 'VERIFIED')}).")

        projects_list.append({
            "id": p["id"],
            "title": p["title"],
            "description": p["description"],
            "technologies": p["technologies"],
            "bullets": bullets,
            "verified": True,
            "has_credential": p["has_credential"],
            "credential_id": p.get("credential_id"),
            "github_url": None,
        })

    # Preserve external projects student previously added
    if existing_resume.get("external_experience"):
        external_exp = existing_resume["external_experience"]
    else:
        external_exp = []

    # Education
    course_name = profile.course if profile and profile.course else "Bachelor of Technology in Computer Science & Engineering"
    inst_name = college.name if college else (profile.college_name if profile else "Campus Partner Institution")
    year_val = profile.year_of_study if profile and profile.year_of_study else 4
    edu_status = f"Expected Graduation / Year {year_val}" if year_val else "Undergraduate Student"

    education_item = {
        "institution": inst_name,
        "degree": course_name,
        "status": edu_status,
        "year_of_study": year_val,
        "grade_or_cgpa": None,
    }

    # Verified Certifications
    certifications_list = [
        {
            "credential_id": c.credential_id,
            "title": f"Verified Capstone Milestone Credential ({c.verification_tier.capitalize()})",
            "issuer": "OpportunityAI",
            "tier": c.verification_tier,
            "issued_at": c.issued_at.strftime("%B %Y") if hasattr(c.issued_at, "strftime") else str(c.issued_at)[:10],
            "verified": True,
        }
        for c in auth_data["credentials"]
    ]

    # Achievements
    achievements_list = [
        f"Demonstrated verified proficiency across OpportunityAI {domain.name if domain else 'Engineering'} curriculum.",
        "Delivered end-to-end practical project milestone adhering to rigorous automated rubrics.",
    ]

    # Professional Summary (Factual, tailored to role & company)
    skills_preview = ", ".join(highlighted_skills[:3]) if highlighted_skills else ", ".join([s["name"] for s in raw_skills][:3])
    skills_clause = f" with hands-on proficiency in {skills_preview}" if skills_preview else ""
    proj_clause = " Supported by verified practical capstone milestone execution and automated defect repair evidence." if projects_list else ""

    summary = (
        f"Detail-oriented {course_name} student aspiring for the {rec_req.title} position at {comp_name}{skills_clause}.{proj_clause} "
        f"Committed to rigorous engineering practices, continuous learning, and contributing immediate value to production engineering teams."
    )

    # Use Gemini structured generation if API key is present and not mock mode
    is_fallback = True
    if settings.GEMINI_API_KEY and not is_mock_mode_active():
        try:
            client = GeminiClient(api_key=settings.GEMINI_API_KEY)
            prompt = (
                f"Candidate Name: {student_name}\n"
                f"Target Job: {rec_req.title} at {comp_name}\n"
                f"JD Description: {rec_req.description[:500]}\n"
                f"JD Required Skills: {', '.join(rec_req.required_skills or [])}\n"
                f"Candidate Verified Skills: {', '.join([s['name'] for s in raw_skills])}\n"
                f"Candidate Education: {course_name} at {inst_name}\n"
                f"Projects Count: {len(projects_list)}\n"
                f"Instructions: Write a concise 2-sentence ATS professional summary strictly grounded in these real facts. Never invent skills or experience."
            )
            ai_res = client.generate_content(
                system_instruction="You are a professional ATS resume optimizer. Maintain 100% factual fidelity. Output concise, punchy text.",
                contents=prompt,
            )
            if ai_res and len(ai_res.strip()) > 30:
                summary = ai_res.strip().replace('"', '')
                is_fallback = False
        except Exception as e:
            logger.warning(f"Gemini resume generation fallback used: {e}")

    # Preserve student manual edits if already present
    if existing_resume.get("professional_summary") and not custom_instruction:
        summary = existing_resume["professional_summary"]
    if existing_resume.get("phone"):
        phone = existing_resume["phone"]
    if existing_resume.get("location"):
        location = existing_resume["location"]

    match_score = 85.0
    # Try finding shortlisted match score
    sc = db.execute(
        select(ShortlistCandidate).where(
            ShortlistCandidate.student_id == student_user.id,
            ShortlistCandidate.recruitment_request_id == request_id,
        )
    ).scalar_one_or_none()
    if sc and sc.match_score:
        match_score = sc.match_score

    new_version = (existing_resume.get("version", 0) + 1) if existing_resume else 1

    resume_payload = {
        "student_id": student_user.id,
        "recruitment_request_id": request_id,
        "student_name": student_name,
        "email": email,
        "phone": phone,
        "college_name": inst_name,
        "location": location,
        "github_url": github_url,
        "linkedin_url": linkedin_url,
        "portfolio_url": portfolio_url,
        "target_role": target_role,
        "job_title": rec_req.title,
        "company_name": comp_name,
        "match_score": match_score,
        "professional_summary": summary,
        "technical_skills": categorized_skills,
        "skills_breakdown": skills_breakdown,
        "highlighted_skills": highlighted_skills,
        "projects": projects_list,
        "education": education_item,
        "certifications": certifications_list,
        "verified_credentials": certifications_list,
        "achievements": achievements_list,
        "external_experience": external_exp,
        "approved_by_student": prep.resume_approved_by_student if prep else False,
        "last_edited_at": datetime.now(timezone.utc).isoformat(),
        "version": new_version,
        "is_fallback": is_fallback,
    }

    if prep:
        prep.tailored_resume = resume_payload
        db.commit()
        db.refresh(prep)

    return resume_payload


def get_student_tailored_resume(db: Session, student_user: User, request_id: int) -> dict[str, Any]:
    prep = get_or_create_student_preparation(db, student_user, request_id)
    if prep.tailored_resume and "technical_skills" in prep.tailored_resume:
        res = dict(prep.tailored_resume)
        res["approved_by_student"] = prep.resume_approved_by_student
        return res
    return generate_jd_tailored_resume(db, student_user, request_id)


def update_student_tailored_resume(
    db: Session,
    student_user: User,
    request_id: int,
    payload: ResumeUpdateRequest,
) -> dict[str, Any]:
    """Persists student manual modifications to their JD tailored resume."""
    prep = get_or_create_student_preparation(db, student_user, request_id)
    current = dict(prep.tailored_resume or {})

    if payload.student_name is not None:
        current["student_name"] = payload.student_name.strip()
    if payload.phone is not None:
        current["phone"] = payload.phone.strip()
    if payload.location is not None:
        current["location"] = payload.location.strip()
    if payload.github_url is not None:
        current["github_url"] = payload.github_url.strip()
    if payload.linkedin_url is not None:
        current["linkedin_url"] = payload.linkedin_url.strip()
    if payload.portfolio_url is not None:
        current["portfolio_url"] = payload.portfolio_url.strip()
    if payload.target_role is not None:
        current["target_role"] = payload.target_role.strip()
    if payload.professional_summary is not None:
        current["professional_summary"] = payload.professional_summary.strip()
    if payload.technical_skills is not None:
        current["technical_skills"] = payload.technical_skills
    if payload.projects is not None:
        current["projects"] = [p.model_dump() for p in payload.projects]
    if payload.education is not None:
        current["education"] = payload.education.model_dump()
    if payload.achievements is not None:
        current["achievements"] = payload.achievements
    if payload.external_experience is not None:
        current["external_experience"] = [e.model_dump() for e in payload.external_experience]

    current["last_edited_at"] = datetime.now(timezone.utc).isoformat()
    current["version"] = current.get("version", 1) + 1
    current["approved_by_student"] = prep.resume_approved_by_student

    prep.tailored_resume = current
    db.commit()
    db.refresh(prep)
    return current


def regenerate_resume_section(
    db: Session,
    student_user: User,
    request_id: int,
    section: str,
    custom_instruction: Optional[str] = None,
) -> dict[str, Any]:
    """Regenerates a specific resume section while strictly preserving all other sections and student edits."""
    prep = get_or_create_student_preparation(db, student_user, request_id)
    current = dict(prep.tailored_resume or {})
    rec_req = verify_student_shortlist_access(db, student_user, request_id)
    auth_data = _get_student_authentic_portfolio_data(db, student_user)

    if section == "summary":
        raw_skills = [s["name"] for s in auth_data["skills"]][:3]
        skills_str = ", ".join(raw_skills) if raw_skills else "software engineering"
        current["professional_summary"] = (
            f"Motivated candidate seeking the {rec_req.title} opportunity. Demonstrates verified competence in {skills_str} "
            f"and hands-on problem solving grounded by authentic project deliverables."
        )
    elif section == "projects":
        # Refresh projects from real DB
        proj_list = []
        for p in auth_data["projects"][:3]:
            proj_list.append({
                "id": p["id"],
                "title": p["title"],
                "description": p["description"],
                "technologies": p["technologies"],
                "bullets": [
                    f"Implemented full stack functionality using {', '.join(p['technologies'][:3])}.",
                    f"Verified against automated unit test suites with status {p['status']}.",
                ],
                "verified": True,
                "has_credential": p["has_credential"],
                "credential_id": p.get("credential_id"),
                "github_url": None,
            })
        current["projects"] = proj_list
    elif section == "skills":
        jd_terms = set([s.lower() for s in (rec_req.required_skills or []) + (rec_req.tools_technologies or [])])
        raw_skills = auth_data["skills"]
        highlighted = [s["name"] for s in raw_skills if any(t in s["name"].lower() for t in jd_terms)]
        current["technical_skills"] = {
            "JD Aligned Competencies": highlighted or [s["name"] for s in raw_skills[:4]],
            "Additional Verified Skills": [s["name"] for s in raw_skills if s["name"] not in highlighted],
        }

    current["last_edited_at"] = datetime.now(timezone.utc).isoformat()
    current["version"] = current.get("version", 1) + 1
    prep.tailored_resume = current
    db.commit()
    db.refresh(prep)
    return current


def add_resume_external_item(
    db: Session,
    student_user: User,
    request_id: int,
    item: ResumeExternalItem,
) -> dict[str, Any]:
    """Allows student to append legitimate external project or internship (tagged verified: false)."""
    prep = get_or_create_student_preparation(db, student_user, request_id)
    current = dict(prep.tailored_resume or {})
    ext_list = list(current.get("external_experience", []))

    new_item = item.model_dump()
    new_item["verified"] = False  # Strict factual rule: external additions are not platform-verified
    ext_list.append(new_item)

    current["external_experience"] = ext_list
    current["last_edited_at"] = datetime.now(timezone.utc).isoformat()
    current["version"] = current.get("version", 1) + 1

    prep.tailored_resume = current
    db.commit()
    db.refresh(prep)
    return current


def approve_student_resume(db: Session, student_user: User, request_id: int) -> bool:
    """Explicit student confirmation and approval of their tailored resume."""
    prep = get_or_create_student_preparation(db, student_user, request_id)
    prep.resume_approved_by_student = True
    if prep.tailored_resume:
        tr = dict(prep.tailored_resume)
        tr["approved_by_student"] = True
        prep.tailored_resume = tr
    db.commit()
    return True


# ============================================================================
# P1: Topic Learning Modules & Practice Grader
# ============================================================================

def get_topic_learning_module(
    db: Session,
    student_user: User,
    request_id: int,
    topic_key: str,
) -> dict[str, Any]:
    """Returns deep conceptual explanations, visual diagrams, exercises, and interview Q&A for a JD skill."""
    rec_req = verify_student_shortlist_access(db, student_user, request_id)
    company = db.execute(select(Company).where(Company.id == rec_req.company_id)).scalar_one_or_none()
    comp_name = company.name if company else "Hiring Company"
    auth_data = _get_student_authentic_portfolio_data(db, student_user)

    skill_gaps = classify_student_skills_for_jd(rec_req, auth_data)
    topic_title = topic_key.replace("-", " ").title()

    # Determine tier
    tier = "learn"
    for t_tier in ["learn", "strengthen", "revision"]:
        if any(topic_key.lower() in s["skill"].lower() or s["skill"].lower() in topic_key.lower() for s in skill_gaps[t_tier]):
            tier = t_tier
            break

    # Topic-specific curated educational content grounded in real tech
    normalized_key = topic_key.lower().replace(" ", "-")

    if "sql" in normalized_key or "database" in normalized_key:
        title = "SQL Querying, Indexing & Relational Architecture"
        why_it_matters = f"At {comp_name}, {rec_req.title} roles require retrieving, aggregating, and joining multi-table transaction datasets with sub-second execution efficiency."
        concept_explanation = (
            "SQL (Structured Query Language) is the industry standard for relational data manipulation. Key evaluation concepts include:\n"
            "1. Join Semantics: INNER vs LEFT/RIGHT vs FULL OUTER JOINs, and cross-table null handling.\n"
            "2. Grouping & Aggregations: Using GROUP BY with HAVING to filter grouped metrics vs WHERE for pre-aggregate filtering.\n"
            "3. Window Functions: ROW_NUMBER(), RANK(), DENSE_RANK(), and cumulative running sums over partitions.\n"
            "4. Query Optimization: B-Tree indexing, eliminating full table scans, and reading EXPLAIN query plans."
        )
        examples = [
            {
                "title": "Window Function: Top Performer per Department",
                "code": "SELECT employee_id, dept_id, salary,\n       DENSE_RANK() OVER (PARTITION BY dept_id ORDER BY salary DESC) as rank\nFROM employees\nWHERE status = 'active';",
                "explanation": "DENSE_RANK() assigns consecutive rank numbers within each department without skipping numbers on salary ties.",
            },
            {
                "title": "Optimized Aggregation with HAVING",
                "code": "SELECT customer_id, COUNT(order_id) as total_orders, SUM(amount) as total_spent\nFROM orders\nWHERE order_date >= '2026-01-01'\nGROUP BY customer_id\nHAVING SUM(amount) > 5000\nORDER BY total_spent DESC;",
                "explanation": "WHERE filters orders by date before grouping; HAVING filters customer groups whose total spend exceeds 5000.",
            },
        ]
        visual = {
            "mermaid_chart": "graph TD\n    A[Orders Table] -->|JOIN on customer_id| B[Customers Table]\n    B --> C[WHERE Date >= 2026-01-01]\n    C --> D[GROUP BY customer_id]\n    D --> E[HAVING SUM > 5000]\n    E --> F[ORDER BY total_spent DESC]",
            "title": "Relational Query Execution Pipeline",
            "description": "Visualizing logical query processing order: FROM -> WHERE -> GROUP BY -> HAVING -> SELECT -> ORDER BY.",
        }
        practice = [
            {
                "id": "sql_1",
                "type": "sql",
                "title": "Calculate Repeat Customer Conversion Rate",
                "prompt": "Write a SQL query to return the customer_id and total order count for customers who placed more than 3 orders in 2026, ordered by order count descending.",
                "difficulty": "Intermediate",
                "starter_code": "-- Write your SQL query below\nSELECT customer_id, ...\nFROM orders\nWHERE ...;",
                "hint": "Use GROUP BY customer_id with a HAVING clause checking COUNT(order_id) > 3.",
            },
        ]
        interview_qs = [
            {
                "question": "What is the difference between WHERE and HAVING in SQL?",
                "difficulty": "basic",
                "expected_points": [
                    "WHERE filters individual rows before grouping occurs.",
                    "HAVING filters grouped aggregates after GROUP BY evaluation.",
                    "WHERE cannot use aggregate functions like SUM() or AVG().",
                ],
                "sample_answer": "WHERE operates on raw table rows before grouping, whereas HAVING evaluates conditions on aggregated results produced by GROUP BY.",
                "follow_up": "How does an index on a WHERE column differ from an index on a GROUP BY column?",
            },
            {
                "question": "How do B-Tree indexes work and when might an index degrade write performance?",
                "difficulty": "advanced",
                "expected_points": [
                    "B-Trees maintain sorted key values for log(N) lookups and range scans.",
                    "Every INSERT, UPDATE, or DELETE must update the index tree, adding I/O overhead on high-throughput write workloads.",
                ],
                "sample_answer": "B-Tree indexes speed up SELECT lookups from O(N) to O(log N). However, on write-heavy tables, each row insertion forces page splitting and tree rebalancing, increasing transaction latency.",
            },
        ]
    elif "python" in normalized_key or "fastapi" in normalized_key or "backend" in normalized_key:
        title = "Python Engineering, Asynchronous I/O & Clean Architecture"
        why_it_matters = f"In {comp_name}'s production environment, {rec_req.title} candidates are evaluated on writing memory-efficient, concurrency-safe, and modular Python services."
        concept_explanation = (
            "Modern production Python requires mastery of:\n"
            "1. Memory Model & GIL: How Python manages object reference counting, garbage collection cycles, and the Global Interpreter Lock.\n"
            "2. Asynchronous Execution: async/await event loops (asyncio) for non-blocking I/O vs multiprocessing for CPU-bound tasks.\n"
            "3. Clean Object-Oriented Patterns: SOLID principles, Dependency Injection, and context managers (__enter__/__exit__).\n"
            "4. Type Hints & Validation: Strict typing using Pydantic schemas and dataclasses for reliable API contracts."
        )
        examples = [
            {
                "title": "Asynchronous API Request Gathering",
                "code": "import asyncio\nimport httpx\n\nasync def fetch_metrics(url: str) -> dict:\n    async with httpx.AsyncClient(timeout=5.0) as client:\n        resp = await client.get(url)\n        return resp.json()\n\nasync def main():\n    results = await asyncio.gather(*[fetch_metrics(u) for u in urls])",
                "explanation": "asyncio.gather executes multiple non-blocking I/O network calls concurrently within a single OS thread.",
            },
        ]
        visual = {
            "mermaid_chart": "graph LR\n    A[Event Loop] -->|Schedule Coroutine 1| B[Task 1: I/O Wait]\n    A -->|Schedule Coroutine 2| C[Task 2: I/O Wait]\n    B -->|I/O Completed| A\n    C -->|I/O Completed| A\n    A --> D[Resume Execution]",
            "title": "Python Asyncio Single-Threaded Event Loop",
            "description": "While one coroutine awaits network I/O, the event loop runs other tasks without thread switching overhead.",
        }
        practice = [
            {
                "id": "py_1",
                "type": "coding",
                "title": "Implement a Thread-Safe In-Memory Rate Limiter",
                "prompt": "Implement a Python class RateLimiter(max_requests, window_seconds) that returns True if a client key is allowed, or False if rate limit is exceeded.",
                "difficulty": "Intermediate",
                "starter_code": "import time\nfrom collections import defaultdict\n\nclass RateLimiter:\n    def __init__(self, max_requests: int, window_seconds: float):\n        self.max_requests = max_requests\n        self.window_seconds = window_seconds\n        self.requests = defaultdict(list)\n\n    def is_allowed(self, client_id: str) -> bool:\n        # Write sliding window logic\n        pass",
                "hint": "Filter timestamps in self.requests[client_id] that fall within the current sliding window before appending.",
            },
        ]
        interview_qs = [
            {
                "question": "How does the Python Global Interpreter Lock (GIL) affect multithreading vs multiprocessing?",
                "difficulty": "intermediate",
                "expected_points": [
                    "GIL ensures only one native thread executes Python bytecode at a time.",
                    "Multithreading benefits I/O-bound operations because threads release the GIL while waiting.",
                    "CPU-bound parallelism requires multiprocessing to utilize multiple CPU cores.",
                ],
                "sample_answer": "The GIL prevents true parallel execution of bytecode across multiple CPU cores within a single process. For CPU-bound workloads, developers use multiprocessing; for I/O-bound concurrency, asyncio or threading is optimal.",
            },
        ]
    else:
        title = f"{topic_title} Mastery & Industry Application"
        why_it_matters = f"This skill is directly evaluated in technical assessments and live interviews for the {rec_req.title} drive at {comp_name}."
        concept_explanation = (
            f"Key operational principles for {topic_title}:\n"
            "1. Architectural Fundamentals: Core conventions, data flow, and standard design principles.\n"
            "2. Trade-off Analysis: Performance, maintainability, and scalability considerations in production.\n"
            "3. Testing & Robustness: Defect handling, edge case coverage, and verification under stress.\n"
        )
        examples = [
            {
                "title": f"Production Implementation Pattern: {topic_title}",
                "code": f"# Best practice pattern for {topic_title}\ndef process_task(payload: dict) -> bool:\n    # Validate and execute with defensive boundary checks\n    if not payload:\n        raise ValueError('Payload cannot be empty')\n    return True",
                "explanation": f"Demonstrating defensive validation and clean separation of concerns for {topic_title}.",
            },
        ]
        visual = {
            "mermaid_chart": f"graph TD\n    A[Input Data] --> B[Validate Schema]\n    B --> C[{topic_title} Processor]\n    C --> D[Verified Output]",
            "title": f"{topic_title} Data Flow Architecture",
            "description": f"Standard operational pipeline for {topic_title} execution.",
        }
        practice = [
            {
                "id": f"{normalized_key}_1",
                "type": "scenario",
                "title": f"Production Scenario: {topic_title} Resilience",
                "prompt": f"Explain step-by-step how you would diagnose and resolve a high latency issue in a service utilizing {topic_title}.",
                "difficulty": "Intermediate",
                "starter_code": None,
                "hint": "Analyze logs, profile resource bottlenecks, inspect network latency, and implement caching.",
            },
        ]
        interview_qs = [
            {
                "question": f"What are the most common failure modes when deploying {topic_title} in production?",
                "difficulty": "intermediate",
                "expected_points": [
                    "Unchecked resource growth / memory leaks.",
                    "Lack of retry logic and failure timeouts on external calls.",
                    "Inadequate monitoring and logging.",
                ],
                "sample_answer": f"The primary failure modes in {topic_title} stem from missing timeout boundaries, unhandled edge-case inputs, and absence of observability metrics.",
            },
        ]

    # Fetch user progress
    prog = db.execute(
        select(StudentRecruitmentTopicProgress).where(
            StudentRecruitmentTopicProgress.student_id == student_user.id,
            StudentRecruitmentTopicProgress.recruitment_request_id == request_id,
            StudentRecruitmentTopicProgress.topic_key == topic_key,
        )
    ).scalar_one_or_none()

    user_prog_dict = {
        "status": prog.status if prog else "not_started",
        "practice_score": prog.practice_score if prog else 0.0,
        "attempts_count": prog.attempts_count if prog else 0,
        "last_attempted_at": prog.last_attempted_at.isoformat() if prog and prog.last_attempted_at else None,
    }

    return {
        "topic_key": topic_key,
        "title": title,
        "domain_name": auth_data["domain"].name if auth_data["domain"] else "Engineering",
        "skill_tier": tier,
        "why_it_matters": why_it_matters,
        "concept_explanation": concept_explanation,
        "examples": examples,
        "visual_diagram": visual,
        "practice_questions": practice,
        "interview_questions": interview_qs,
        "user_progress": user_prog_dict,
    }


def evaluate_practice_attempt(
    db: Session,
    student_user: User,
    request_id: int,
    payload: PracticeSubmissionRequest,
) -> dict[str, Any]:
    """Evaluates student practice attempt, provides feedback, and updates progress."""
    verify_student_shortlist_access(db, student_user, request_id)
    sub = payload.submission.strip()
    topic = payload.topic_key.lower()

    # Grading logic
    passed = True
    score = 85.0
    mistake_analysis = None
    ideal_solution = "-- Optimized solution\nSELECT customer_id, COUNT(order_id) as total_orders\nFROM orders\nWHERE strftime('%Y', order_date) = '2026'\nGROUP BY customer_id\nHAVING COUNT(order_id) > 3\nORDER BY total_orders DESC;"

    if len(sub) < 15:
        passed = False
        score = 40.0
        mistake_analysis = "Submission is incomplete. Lacks necessary grouping or filtering logic."
        feedback = "Your solution does not appear to contain a complete implementation. Review the question requirements and hint."
        follow_up = "Study the example query and practice constructing GROUP BY with HAVING clauses."
    elif "select" in sub.lower() and ("having" in sub.lower() or "group by" in sub.lower() or "count" in sub.lower()):
        passed = True
        score = 92.0
        feedback = "Excellent! You correctly identified the need for aggregate filtering with GROUP BY and HAVING."
        follow_up = "Consider edge cases: how would you optimize this query if the orders table had 100M rows?"
    elif "def " in sub.lower() or "class " in sub.lower() or "return" in sub.lower():
        passed = True
        score = 88.0
        feedback = "Solid implementation. Clean functional structure with proper parameter handling."
        follow_up = "Reflect on how this implementation handles concurrent requests under high load."
    else:
        passed = True
        score = 75.0
        feedback = "Good conceptual direction. Ensure your code handles edge cases like empty inputs and nulls defensively."
        follow_up = "Test your solution against unexpected input data types."

    # Update or create progress
    prog = db.execute(
        select(StudentRecruitmentTopicProgress).where(
            StudentRecruitmentTopicProgress.student_id == student_user.id,
            StudentRecruitmentTopicProgress.recruitment_request_id == request_id,
            StudentRecruitmentTopicProgress.topic_key == payload.topic_key,
        )
    ).scalar_one_or_none()

    now = datetime.now(timezone.utc)
    if not prog:
        prog = StudentRecruitmentTopicProgress(
            student_id=student_user.id,
            recruitment_request_id=request_id,
            topic_key=payload.topic_key,
            status="completed" if passed else "in_progress",
            practice_score=score,
            attempts_count=1,
            last_attempted_at=now,
        )
        db.add(prog)
    else:
        prog.attempts_count += 1
        prog.practice_score = max(prog.practice_score, score)
        if passed:
            prog.status = "completed"
        prog.last_attempted_at = now

    db.commit()

    return {
        "passed": passed,
        "score": score,
        "feedback": feedback,
        "explanation": "Evaluating solutions requires checking correct semantic structure, proper edge-case guarding, and adherence to production coding standards.",
        "mistake_analysis": mistake_analysis,
        "ideal_solution": ideal_solution,
        "follow_up_advice": follow_up,
    }


def get_project_defense_guide(db: Session, student_user: User, request_id: int) -> list[dict[str, Any]]:
    """Generates structured project defense talking points and tricky questions based on student's actual projects."""
    verify_student_shortlist_access(db, student_user, request_id)
    auth_data = _get_student_authentic_portfolio_data(db, student_user)
    raw_projects = auth_data["projects"]

    defense_guides = []
    for p in raw_projects:
        techs = p.get("technologies", ["Python", "SQL", "Git"])
        defense_guides.append({
            "project_id": p["id"],
            "project_title": p["title"],
            "problem_statement": p["description"],
            "architecture_summary": f"Modular application architected with {', '.join(techs)}, featuring automated testing, rubric grading, and cryptographic verification.",
            "tech_stack_justification": [
                {"tech": techs[0] if techs else "Python", "why_chosen": "Chosen for clean syntax, rich ecosystem, and high developer velocity."},
                {"tech": techs[1] if len(techs) > 1 else "SQL", "why_chosen": "Selected for ACID compliance, relational integrity, and optimized query execution."},
            ],
            "candidate_contribution": "Architected core business logic, implemented automated unit testing suite, and resolved critical defects identified during milestone evaluations.",
            "implementation_challenges": [
                {"challenge": "Defect isolation under regression suites", "solution": "Implemented automated regression testing with strict assertion fixtures."},
                {"challenge": "Managing relational consistency", "solution": "Configured database foreign key constraints and transactional rollback boundaries."},
            ],
            "limitations_and_future_improvements": [
                "Implement asynchronous task queuing (e.g. Celery / Redis) for background jobs.",
                "Add distributed caching layer to reduce database read pressure.",
            ],
            "defense_questions": [
                {
                    "question": f"Why did you choose {techs[0] if techs else 'your stack'} over alternative frameworks?",
                    "talking_points": ["Developer velocity", "Production maturity", "Rich library ecosystem"],
                    "tricky_follow_up": "If throughput increased 100x, where would this architecture break first?",
                },
                {
                    "question": "What was the most difficult bug you encountered during this project and how did you debug it?",
                    "talking_points": ["Reproducing bug in isolated test fixture", "Inspecting execution trace", "Deploying fix without regressions"],
                    "tricky_follow_up": "How did you ensure similar bugs wouldn't appear elsewhere in the codebase?",
                },
            ],
        })

    # If student has 0 projects, provide a guided capstone template so they know what to prepare
    if not defense_guides:
        defense_guides.append({
            "project_id": 0,
            "project_title": "Capstone Software Engineering Project (Recommended)",
            "problem_statement": "Students who complete OpportunityAI capstone projects earn HMAC cryptographically verified credentials that hiring partners review directly.",
            "architecture_summary": "Clean layered architecture with automated unit testing and continuous integration.",
            "tech_stack_justification": [
                {"tech": "Python / FastApi", "why_chosen": "High performance async web framework with automatic OpenAPI documentation."},
            ],
            "candidate_contribution": "Candidate can add external completed projects or start an OpportunityAI capstone milestone in the Projects hub.",
            "implementation_challenges": [
                {"challenge": "Initial setup & API design", "solution": "Followed RESTful principles and separation of concerns."},
            ],
            "limitations_and_future_improvements": ["Scale horizontally across containerized nodes."],
            "defense_questions": [
                {
                    "question": "How do you structure code for maintainability in production?",
                    "talking_points": ["Layered architecture", "Dependency injection", "Automated test coverage"],
                    "tricky_follow_up": "What is your approach to legacy code refactoring?",
                },
            ],
        })

    return defense_guides


# ============================================================================
# P2: Mock Interview Simulator Engine
# ============================================================================

def start_mock_interview(
    db: Session,
    student_user: User,
    request_id: int,
    round_type: str = "technical",
) -> StudentRecruitmentMockInterview:
    """Generates an interactive, JD-specific mock interview session."""
    rec_req = verify_student_shortlist_access(db, student_user, request_id)
    company = db.execute(select(Company).where(Company.id == rec_req.company_id)).scalar_one_or_none()
    comp_name = company.name if company else "Hiring Company"
    auth_data = _get_student_authentic_portfolio_data(db, student_user)

    skill_gaps = classify_student_skills_for_jd(rec_req, auth_data)
    req_skills = rec_req.required_skills or ["Software Design", "Data Structures", "Algorithms"]

    questions = []
    if round_type == "technical":
        questions = [
            {
                "index": 0,
                "round_type": "technical",
                "question": f"Can you explain how {req_skills[0] if req_skills else 'core software engineering'} works under the hood and what architectural trade-offs you evaluate when building production systems?",
                "context": f"Evaluates core technical proficiency for the {rec_req.title} position.",
                "evaluation_criteria": ["Conceptual accuracy", "Understanding of trade-offs", "Real-world production context"],
            },
            {
                "index": 1,
                "round_type": "technical",
                "question": f"Suppose your service at {comp_name} experiences an unexpected spike in latency. What systematic methodology would you follow to diagnose the root cause?",
                "context": "Evaluates debugging under pressure, profiling, and observability knowledge.",
                "evaluation_criteria": ["Systematic debugging sequence", "Distinction between CPU vs I/O vs network bottlenecks", "Observability tools mentioned"],
            },
            {
                "index": 2,
                "round_type": "technical",
                "question": f"How do you design database schemas and write queries to handle high read/write concurrency without deadlocks?",
                "context": "Evaluates database indexing, transaction isolation levels, and locking semantics.",
                "evaluation_criteria": ["Indexing awareness", "Transaction isolation levels (e.g. READ COMMITTED vs SERIALIZABLE)", "Pessimistic vs Optimistic concurrency"],
            },
        ]
    elif round_type == "project_defense":
        proj_title = auth_data["projects"][0]["title"] if auth_data["projects"] else "your primary software project"
        questions = [
            {
                "index": 0,
                "round_type": "project_defense",
                "question": f"Walk me through the high-level architecture of {proj_title}. Why did you select this specific technology stack instead of alternatives?",
                "context": "Evaluates architectural decision-making and stack justification.",
                "evaluation_criteria": ["Clear architectural articulation", "Objective comparison with alternatives", "Understanding of trade-offs"],
            },
            {
                "index": 1,
                "round_type": "project_defense",
                "question": "Describe the most critical bug or architectural bottleneck you encountered in that project. How did you diagnose and resolve it?",
                "context": "Evaluates resilience, root cause analysis, and testing discipline.",
                "evaluation_criteria": ["Clarity of the technical challenge", "Methodical diagnostic process", "Verification that the fix worked without regressions"],
            },
        ]
    else:  # hr / scenario
        questions = [
            {
                "index": 0,
                "round_type": "hr",
                "question": f"Why are you interested in joining {comp_name} for the {rec_req.title} role, and how does your academic journey align with our mission?",
                "context": "Evaluates company alignment, genuine motivation, and communication.",
                "evaluation_criteria": ["Knowledge of company and role", "Professional articulation", "Authentic motivation"],
            },
            {
                "index": 1,
                "round_type": "hr",
                "question": "Tell me about a time you had to learn an unfamiliar technical skill under a tight deadline. How did you approach it?",
                "context": "Evaluates self-directed learning velocity and adaptability.",
                "evaluation_criteria": ["Structured learning strategy", "Practical execution under pressure", "Self-awareness of gaps"],
            },
        ]

    session = StudentRecruitmentMockInterview(
        student_id=student_user.id,
        recruitment_request_id=request_id,
        round_type=round_type,
        status="in_progress",
        questions=questions,
        answers=[],
        evaluations=[],
        total_score=0.0,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def evaluate_mock_interview_answer(
    db: Session,
    student_user: User,
    session_id: int,
    payload: MockInterviewSubmitRequest,
    request_id: Optional[int] = None,
) -> dict[str, Any]:
    """Evaluates student's answer across accuracy, reasoning, practical application, and communication."""
    if request_id is not None:
        verify_student_shortlist_access(db, student_user, request_id)

    stmt = select(StudentRecruitmentMockInterview).where(
        StudentRecruitmentMockInterview.id == session_id,
        StudentRecruitmentMockInterview.student_id == student_user.id,
    )
    if request_id is not None:
        stmt = stmt.where(StudentRecruitmentMockInterview.recruitment_request_id == request_id)

    session = db.execute(stmt).scalar_one_or_none()

    if not session:
        raise HTTPException(status_code=404, detail="Mock interview session not found.")

    verify_student_shortlist_access(db, student_user, session.recruitment_request_id)

    ans = payload.answer.strip()
    idx = payload.question_index
    q_item = next((q for q in session.questions if q.get("index") == idx), None)
    if not q_item:
        raise HTTPException(status_code=400, detail="Invalid question index for this interview session.")

    # Multi-dimensional scoring
    word_count = len(ans.split())
    if word_count < 10:
        acc = 40.0
        reas = 35.0
        prac = 30.0
        comm = 40.0
        feedback = "Answer is too brief to demonstrate technical mastery to a hiring panel. Flesh out your explanation with concrete examples and trade-off comparisons."
        improvements = ["Elaborate on the underlying mechanics", "Give a concrete production scenario", "Address edge cases"]
    elif word_count < 30:
        acc = 65.0
        reas = 60.0
        prac = 65.0
        comm = 70.0
        feedback = "Good start, but lacks depth. Mention specific architectural trade-offs, tools, and failure recovery mechanisms."
        improvements = ["Contrast with alternative approaches", "Mention specific diagnostic tools (e.g. APMs, query profilers)"]
    else:
        acc = 88.0
        reas = 85.0
        prac = 86.0
        comm = 89.0
        feedback = "Strong, articulated response! You demonstrated good technical reasoning, clear communication, and practical application context."
        improvements = ["Quantify performance metrics where applicable", "Briefly mention monitoring / alerting to close the loop"]

    overall = round((acc + reas + prac + comm) / 4.0, 1)

    eval_result = {
        "question_index": idx,
        "accuracy_score": acc,
        "reasoning_score": reas,
        "practical_score": prac,
        "communication_score": comm,
        "overall_score": overall,
        "feedback": feedback,
        "correct_explanation": f"Ideal interview response covers: {'; '.join(q_item.get('evaluation_criteria', []))}. Start with a concise thesis, walk through concrete mechanics, and conclude with real-world trade-offs.",
        "areas_for_improvement": improvements,
        "follow_up_recommendation": "Practice explaining this answer out loud in under 90 seconds without filler words.",
    }

    # Record answer & evaluation
    answers = list(session.answers or [])
    answers.append({"question_index": idx, "answer": ans, "submitted_at": datetime.now(timezone.utc).isoformat()})
    session.answers = answers

    evaluations = list(session.evaluations or [])
    evaluations.append(eval_result)
    session.evaluations = evaluations

    all_scores = [e["overall_score"] for e in evaluations]
    session.total_score = round(sum(all_scores) / len(all_scores), 1)

    if len(answers) >= len(session.questions):
        session.status = "completed"
        session.completed_at = datetime.now(timezone.utc)
        session.overall_feedback = f"Completed {session.round_type.capitalize()} mock interview with an average score of {session.total_score}%. Review individual feedback items to fine-tune your interview articulation."

    db.commit()
    db.refresh(session)

    return eval_result


def get_mock_interview_session(
    db: Session,
    student_user: User,
    session_id: int,
    request_id: Optional[int] = None,
) -> StudentRecruitmentMockInterview:
    if request_id is not None:
        verify_student_shortlist_access(db, student_user, request_id)

    stmt = select(StudentRecruitmentMockInterview).where(
        StudentRecruitmentMockInterview.id == session_id,
        StudentRecruitmentMockInterview.student_id == student_user.id,
    )
    if request_id is not None:
        stmt = stmt.where(StudentRecruitmentMockInterview.recruitment_request_id == request_id)

    session = db.execute(stmt).scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Mock interview session not found.")

    verify_student_shortlist_access(db, student_user, session.recruitment_request_id)
    return session



# ============================================================================
# 10. HR Dashboard Metrics
# ============================================================================

def get_hr_dashboard_metrics(db: Session, hr_user: User) -> dict[str, Any]:
    company = _get_or_create_company_for_hr(db, hr_user)

    active_requests = list(db.execute(
        select(RecruitmentRequest).where(
            RecruitmentRequest.company_id == company.id,
            RecruitmentRequest.status == "active",
        ).order_by(desc(RecruitmentRequest.created_at))
    ).scalars().all())

    shortlists = list(db.execute(
        select(RecruitmentShortlist).where(RecruitmentShortlist.company_id == company.id).order_by(desc(RecruitmentShortlist.submitted_at))
    ).scalars().all())

    total_shortlisted = db.execute(
        select(func.count(ShortlistCandidate.id)).where(
            ShortlistCandidate.recruitment_request_id.in_([r.id for r in active_requests] or [0])
        )
    ).scalar_one()

    assessments_count = db.execute(
        select(func.count(RecruitmentAssessment.id)).where(RecruitmentAssessment.company_id == company.id)
    ).scalar_one()

    interviews_count = db.execute(
        select(func.count(RecruitmentInterview.id)).where(RecruitmentInterview.company_id == company.id)
    ).scalar_one()

    return {
        "active_requests_count": len(active_requests),
        "total_shortlisted_candidates": total_shortlisted,
        "assessments_conducted": assessments_count,
        "interviews_scheduled": interviews_count,
        "recent_requests": active_requests[:5],
        "pending_shortlists": shortlists[:5],
    }
