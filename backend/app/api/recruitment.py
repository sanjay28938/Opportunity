from typing import Optional, Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import (
    get_db,
    get_current_user,
    require_student,
    require_head_admin,
    require_admin,
    require_hr,
    require_hr_or_admin,
)
from app.models.user import User
from app.models.college import College
from app.models.domain import Domain
from app.models.company import RecruitmentRequest, ShortlistCandidate
from app.schemas.recruitment import (
    HRRegisterRequest,
    HRAccessRequestResponse,
    HRApprovalActionRequest,
    JDAnalysisRequest,
    JDAnalysisResponse,
    RecruitmentRequestCreate,
    RecruitmentRequestResponse,
    CandidateMatchResult,
    ShortlistSubmitRequest,
    RecruitmentShortlistResponse,
    AdminShortlistReviewRequest,
    ShortlistCandidateResponse,
    CandidatePortfolioResponse,
    AssessmentCreateRequest,
    AssessmentResponse,
    InterviewCreateRequest,
    InterviewUpdateRequest,
    InterviewResponse,
    StudentRecruitmentDashboardResponse,
    StudentPreparationRoadmapResponse,
    StudentTailoredResumeResponse,
    ChecklistUpdateRequest,
    HRDashboardMetricsResponse,
    ResumeUpdateRequest,
    ResumeRegenerateSectionRequest,
    ResumeExternalItem,
    TopicLearningModuleResponse,
    PracticeSubmissionRequest,
    PracticeEvaluationResponse,
    StudentProjectDefenseListResponse,
    MockInterviewSubmitRequest,
    MockInterviewAnswerEvaluation,
    MockInterviewSessionResponse,
)
from app.services import recruitment_service

router = APIRouter(prefix="/recruitment", tags=["recruitment"])


# ============================================================================
# 1. Public HR Registration
# ============================================================================

@router.post("/hr-signup", response_model=HRAccessRequestResponse, status_code=status.HTTP_201_CREATED)
def hr_signup(payload: HRRegisterRequest, db: Session = Depends(get_db)):
    """Public registration endpoint for HR recruiters (role='hr_pending')."""
    return recruitment_service.register_hr(db, payload)


@router.get("/colleges")
def list_available_colleges(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_hr_or_admin),
):
    """List registered institutions for targeting campus recruitment drives."""
    query = db.query(College).filter(College.status == "active")
    if current_user.role == "college_admin":
        if not current_user.college_id:
            return []
        query = query.filter(College.id == current_user.college_id)
    colleges = query.order_by(College.name).all()
    return [{"id": c.id, "name": c.name, "city": c.city} for c in colleges]



# ============================================================================
# 2. Admin HR Access Approvals & Shortlist Oversight
# ============================================================================

@router.get("/admin/hr-requests", response_model=list[HRAccessRequestResponse])
def get_hr_requests(
    status_filter: Optional[str] = Query(None, alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_head_admin),
):
    """Head Admin view of platform-wide HR registration requests."""
    return recruitment_service.list_hr_requests(db, status_filter)


@router.post("/admin/hr-requests/{request_id}/approve", response_model=HRAccessRequestResponse)
def approve_hr_request(
    request_id: int,
    payload: HRApprovalActionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_head_admin),
):
    """Head Admin approves an HR registration request, promoting user to 'hr'."""
    return recruitment_service.approve_hr_request(db, request_id, current_user, payload.admin_notes)


@router.post("/admin/hr-requests/{request_id}/reject", response_model=HRAccessRequestResponse)
def reject_hr_request(
    request_id: int,
    payload: HRApprovalActionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_head_admin),
):
    """Head Admin rejects an HR registration request."""
    return recruitment_service.reject_hr_request(db, request_id, current_user, payload.admin_notes)


@router.get("/admin/shortlists", response_model=list[RecruitmentShortlistResponse])
def get_admin_shortlists(
    status_filter: Optional[str] = Query(None, alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Admin lists candidate shortlists (College Admins scoped strictly to own college)."""
    shortlists = recruitment_service.list_admin_shortlists(db, status_filter, actor_user=current_user)
    out = []
    for s in shortlists:
        req = recruitment_service.get_recruitment_request(db, s.recruitment_request_id)
        target_college = db.query(College).filter(College.id == req.target_college_id).first() if req.target_college_id else None
        raw_cands = s.candidates
        if current_user.role == "college_admin":
            raw_cands = [
                c for c in raw_cands
                if c.student and c.student.college_id == current_user.college_id
            ]
        cands = [
            ShortlistCandidateResponse(
                id=c.id,
                shortlist_id=c.shortlist_id,
                student_id=c.student_id,
                student_name=c.student.full_name if c.student else "Student",
                student_email=c.student.email if c.student else "",
                college_name=c.student.college.name if (c.student and c.student.college) else None,
                domain_name=None,
                match_score=c.match_score,
                matched_skills=c.matched_skills or [],
                missing_skills=c.missing_skills or [],
                relevant_projects=c.relevant_projects or [],
                match_reasons=c.match_reasons or [],
                added_by=c.added_by,
                status=c.status,
                student_consent=c.student_consent,
                created_at=c.created_at,
            )
            for c in raw_cands
        ]
        out.append(RecruitmentShortlistResponse(
            id=s.id,
            recruitment_request_id=s.recruitment_request_id,
            job_title=req.title,
            company_id=s.company_id,
            company_name=s.company.name if s.company else "Company",
            college_scope=req.college_scope,
            target_college_name=target_college.name if target_college else None,
            submitted_by_hr_id=s.submitted_by_hr_id,
            submitted_by_hr_name=s.submitted_by.full_name if s.submitted_by else "HR",
            status=s.status,
            admin_notes=s.admin_notes,
            submitted_at=s.submitted_at,
            reviewed_at=s.reviewed_at,
            reviewed_by_admin_id=s.reviewed_by_admin_id,
            candidates=cands,
        ))
    return out


@router.post("/admin/shortlists/{shortlist_id}/review", response_model=RecruitmentShortlistResponse)
def review_admin_shortlist(
    shortlist_id: int,
    payload: AdminShortlistReviewRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_head_admin),
):
    """Admin approves or rejects a candidate shortlist."""
    s = recruitment_service.admin_review_shortlist(db, shortlist_id, current_user, payload.action, payload.admin_notes)
    req = recruitment_service.get_recruitment_request(db, s.recruitment_request_id)
    target_college = db.query(College).filter(College.id == req.target_college_id).first() if req.target_college_id else None
    cands = [
        ShortlistCandidateResponse(
            id=c.id,
            shortlist_id=c.shortlist_id,
            student_id=c.student_id,
            student_name=c.student.full_name if c.student else "Student",
            student_email=c.student.email if c.student else "",
            college_name=c.student.college.name if (c.student and c.student.college) else None,
            domain_name=None,
            match_score=c.match_score,
            matched_skills=c.matched_skills or [],
            missing_skills=c.missing_skills or [],
            relevant_projects=c.relevant_projects or [],
            match_reasons=c.match_reasons or [],
            added_by=c.added_by,
            status=c.status,
            student_consent=c.student_consent,
            created_at=c.created_at,
        )
        for c in s.candidates
    ]
    return RecruitmentShortlistResponse(
        id=s.id,
        recruitment_request_id=s.recruitment_request_id,
        job_title=req.title,
        company_id=s.company_id,
        company_name=s.company.name if s.company else "Company",
        college_scope=req.college_scope,
        target_college_name=target_college.name if target_college else None,
        submitted_by_hr_id=s.submitted_by_hr_id,
        submitted_by_hr_name=s.submitted_by.full_name if s.submitted_by else "HR",
        status=s.status,
        admin_notes=s.admin_notes,
        submitted_at=s.submitted_at,
        reviewed_at=s.reviewed_at,
        reviewed_by_admin_id=s.reviewed_by_admin_id,
        candidates=cands,
    )


@router.post("/admin/shortlists/{shortlist_id}/candidates/{student_id}")
def admin_modify_shortlist_candidate(
    shortlist_id: int,
    student_id: int,
    action: str = Query(..., pattern="^(add|remove)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_head_admin),
):
    """Admin adds or removes an individual candidate from a shortlist."""
    cand = recruitment_service.admin_modify_shortlist_candidate(db, shortlist_id, student_id, action)
    return {"success": True, "student_id": student_id, "status": cand.status, "action": action}


# ============================================================================
# 3. HR Endpoints
# ============================================================================

@router.get("/hr/dashboard", response_model=HRDashboardMetricsResponse)
def get_hr_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_hr),
):
    """HR recruiter dashboard metrics, active recruitment requests, and shortlists."""
    data = recruitment_service.get_hr_dashboard_metrics(db, current_user)
    recent_requests_res = []
    for r in data["recent_requests"]:
        company = r.company
        target_coll = r.target_college
        domain = r.domain
        recent_requests_res.append(RecruitmentRequestResponse(
            id=r.id,
            company_id=r.company_id,
            company_name=company.name if company else "Company",
            company_website=company.website if company else None,
            hr_user_id=r.hr_user_id,
            hr_name=r.hr_user.full_name if r.hr_user else "HR",
            title=r.title,
            description=r.description,
            location=r.location,
            employment_type=r.employment_type,
            deadline=r.deadline,
            college_scope=r.college_scope,
            target_college_id=r.target_college_id,
            target_college_name=target_coll.name if target_coll else None,
            domain_id=r.domain_id,
            domain_name=domain.name if domain else None,
            required_skills=r.required_skills or [],
            optional_skills=r.optional_skills or [],
            tools_technologies=r.tools_technologies or [],
            responsibilities=r.responsibilities or [],
            experience_requirements=r.experience_requirements,
            education_requirements=r.education_requirements,
            keywords=r.keywords or [],
            matching_threshold=r.matching_threshold,
            status=r.status,
            created_at=r.created_at,
            updated_at=r.updated_at,
            candidate_matches_count=0,
            shortlists_count=len(r.shortlists),
        ))

    pending_shortlists_res = []
    for s in data["pending_shortlists"]:
        req = s.recruitment_request
        cands = [
            ShortlistCandidateResponse(
                id=c.id,
                shortlist_id=c.shortlist_id,
                student_id=c.student_id,
                student_name=c.student.full_name if c.student else "Student",
                student_email=c.student.email if c.student else "",
                college_name=c.student.college.name if (c.student and c.student.college) else None,
                domain_name=None,
                match_score=c.match_score,
                matched_skills=c.matched_skills or [],
                missing_skills=c.missing_skills or [],
                relevant_projects=c.relevant_projects or [],
                match_reasons=c.match_reasons or [],
                added_by=c.added_by,
                status=c.status,
                student_consent=c.student_consent,
                created_at=c.created_at,
            )
            for c in s.candidates
        ]
        pending_shortlists_res.append(RecruitmentShortlistResponse(
            id=s.id,
            recruitment_request_id=s.recruitment_request_id,
            job_title=req.title if req else "Job",
            company_id=s.company_id,
            company_name=s.company.name if s.company else "Company",
            college_scope=req.college_scope if req else "all",
            target_college_name=req.target_college.name if (req and req.target_college) else None,
            submitted_by_hr_id=s.submitted_by_hr_id,
            submitted_by_hr_name=s.submitted_by.full_name if s.submitted_by else "HR",
            status=s.status,
            admin_notes=s.admin_notes,
            submitted_at=s.submitted_at,
            reviewed_at=s.reviewed_at,
            reviewed_by_admin_id=s.reviewed_by_admin_id,
            candidates=cands,
        ))

    return HRDashboardMetricsResponse(
        active_requests_count=data["active_requests_count"],
        total_shortlisted_candidates=data["total_shortlisted_candidates"],
        assessments_conducted=data["assessments_conducted"],
        interviews_scheduled=data["interviews_scheduled"],
        recent_requests=recent_requests_res,
        pending_shortlists=pending_shortlists_res,
    )


@router.post("/analyze-jd", response_model=JDAnalysisResponse)
def analyze_job_description(
    payload: JDAnalysisRequest,
    current_user: User = Depends(require_hr_or_admin),
):
    """AI JD Parser extracts skills, tools, responsibilities, and requirements."""
    res = recruitment_service.analyze_jd(payload.jd_text, payload.job_title)
    return JDAnalysisResponse(**res)


@router.post("/requests", response_model=RecruitmentRequestResponse)
def create_recruitment_request(
    payload: RecruitmentRequestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_hr),
):
    """Create a recruitment request with full JD and college scope ('specific' vs 'all')."""
    r = recruitment_service.create_recruitment_request(db, current_user, payload)
    company = r.company
    target_coll = r.target_college
    domain = r.domain
    return RecruitmentRequestResponse(
        id=r.id,
        company_id=r.company_id,
        company_name=company.name if company else "Company",
        company_website=company.website if company else None,
        hr_user_id=r.hr_user_id,
        hr_name=r.hr_user.full_name if r.hr_user else "HR",
        title=r.title,
        description=r.description,
        location=r.location,
        employment_type=r.employment_type,
        deadline=r.deadline,
        college_scope=r.college_scope,
        target_college_id=r.target_college_id,
        target_college_name=target_coll.name if target_coll else None,
        domain_id=r.domain_id,
        domain_name=domain.name if domain else None,
        required_skills=r.required_skills or [],
        optional_skills=r.optional_skills or [],
        tools_technologies=r.tools_technologies or [],
        responsibilities=r.responsibilities or [],
        experience_requirements=r.experience_requirements,
        education_requirements=r.education_requirements,
        keywords=r.keywords or [],
        matching_threshold=r.matching_threshold,
        status=r.status,
        created_at=r.created_at,
        updated_at=r.updated_at,
        candidate_matches_count=0,
        shortlists_count=0,
    )


@router.get("/requests", response_model=list[RecruitmentRequestResponse])
def list_recruitment_requests(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_hr_or_admin),
):
    """List recruitment requests scoped by HR company or College Admin institution."""
    if current_user.role == "hr":
        reqs = recruitment_service.list_recruitment_requests(db, hr_user=current_user)
    elif current_user.role == "college_admin":
        if not current_user.college_id:
            return []
        reqs = recruitment_service.list_recruitment_requests(db, college_id=current_user.college_id)
    else:
        reqs = recruitment_service.list_recruitment_requests(db, None)
    out = []
    for r in reqs:
        company = r.company
        target_coll = r.target_college
        domain = r.domain
        out.append(RecruitmentRequestResponse(
            id=r.id,
            company_id=r.company_id,
            company_name=company.name if company else "Company",
            company_website=company.website if company else None,
            hr_user_id=r.hr_user_id,
            hr_name=r.hr_user.full_name if r.hr_user else "HR",
            title=r.title,
            description=r.description,
            location=r.location,
            employment_type=r.employment_type,
            deadline=r.deadline,
            college_scope=r.college_scope,
            target_college_id=r.target_college_id,
            target_college_name=target_coll.name if target_coll else None,
            domain_id=r.domain_id,
            domain_name=domain.name if domain else None,
            required_skills=r.required_skills or [],
            optional_skills=r.optional_skills or [],
            tools_technologies=r.tools_technologies or [],
            responsibilities=r.responsibilities or [],
            experience_requirements=r.experience_requirements,
            education_requirements=r.education_requirements,
            keywords=r.keywords or [],
            matching_threshold=r.matching_threshold,
            status=r.status,
            created_at=r.created_at,
            updated_at=r.updated_at,
            candidate_matches_count=0,
            shortlists_count=len(r.shortlists),
        ))
    return out


@router.get("/requests/{request_id}", response_model=RecruitmentRequestResponse)
def get_recruitment_request_detail(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_hr_or_admin),
):
    """Get single recruitment request details."""
    r = recruitment_service.get_recruitment_request(db, request_id)
    recruitment_service.verify_request_access(db, r, current_user)
    company = r.company
    target_coll = r.target_college
    domain = r.domain
    return RecruitmentRequestResponse(
        id=r.id,
        company_id=r.company_id,
        company_name=company.name if company else "Company",
        company_website=company.website if company else None,
        hr_user_id=r.hr_user_id,
        hr_name=r.hr_user.full_name if r.hr_user else "HR",
        title=r.title,
        description=r.description,
        location=r.location,
        employment_type=r.employment_type,
        deadline=r.deadline,
        college_scope=r.college_scope,
        target_college_id=r.target_college_id,
        target_college_name=target_coll.name if target_coll else None,
        domain_id=r.domain_id,
        domain_name=domain.name if domain else None,
        required_skills=r.required_skills or [],
        optional_skills=r.optional_skills or [],
        tools_technologies=r.tools_technologies or [],
        responsibilities=r.responsibilities or [],
        experience_requirements=r.experience_requirements,
        education_requirements=r.education_requirements,
        keywords=r.keywords or [],
        matching_threshold=r.matching_threshold,
        status=r.status,
        created_at=r.created_at,
        updated_at=r.updated_at,
        candidate_matches_count=0,
        shortlists_count=len(r.shortlists),
    )


@router.get("/requests/{request_id}/candidates", response_model=list[CandidateMatchResult])
def match_candidates(
    request_id: int,
    threshold: Optional[float] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_hr_or_admin),
):
    """Explainable AI student matching with real platform evidence and college scope."""
    rec_req = recruitment_service.get_recruitment_request(db, request_id)
    recruitment_service.verify_request_access(db, rec_req, current_user)
    college_filter = current_user.college_id if current_user.role == "college_admin" else None
    return recruitment_service.match_candidates_for_request(
        db,
        request_id,
        threshold,
        college_filter_id=college_filter,
    )


@router.post("/requests/{request_id}/shortlist", response_model=RecruitmentShortlistResponse)
def submit_shortlist(
    request_id: int,
    payload: ShortlistSubmitRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_hr),
):
    """HR submits proposed shortlist of candidates to Admin for review."""
    s = recruitment_service.submit_shortlist_to_admin(db, request_id, current_user, payload.student_ids, payload.notes)
    req = recruitment_service.get_recruitment_request(db, s.recruitment_request_id)
    target_college = db.query(College).filter(College.id == req.target_college_id).first() if req.target_college_id else None
    cands = [
        ShortlistCandidateResponse(
            id=c.id,
            shortlist_id=c.shortlist_id,
            student_id=c.student_id,
            student_name=c.student.full_name if c.student else "Student",
            student_email=c.student.email if c.student else "",
            college_name=c.student.college.name if (c.student and c.student.college) else None,
            domain_name=None,
            match_score=c.match_score,
            matched_skills=c.matched_skills or [],
            missing_skills=c.missing_skills or [],
            relevant_projects=c.relevant_projects or [],
            match_reasons=c.match_reasons or [],
            added_by=c.added_by,
            status=c.status,
            student_consent=c.student_consent,
            created_at=c.created_at,
        )
        for c in s.candidates
    ]
    return RecruitmentShortlistResponse(
        id=s.id,
        recruitment_request_id=s.recruitment_request_id,
        job_title=req.title,
        company_id=s.company_id,
        company_name=s.company.name if s.company else "Company",
        college_scope=req.college_scope,
        target_college_name=target_college.name if target_college else None,
        submitted_by_hr_id=s.submitted_by_hr_id,
        submitted_by_hr_name=s.submitted_by.full_name if s.submitted_by else "HR",
        status=s.status,
        admin_notes=s.admin_notes,
        submitted_at=s.submitted_at,
        reviewed_at=s.reviewed_at,
        reviewed_by_admin_id=s.reviewed_by_admin_id,
        candidates=cands,
    )


@router.get("/requests/{request_id}/shortlist", response_model=Optional[RecruitmentShortlistResponse])
def get_request_shortlist(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_hr_or_admin),
):
    """View current shortlist for a recruitment request."""
    req = recruitment_service.get_recruitment_request(db, request_id)
    recruitment_service.verify_request_access(db, req, current_user)
    s = db.query(recruitment_service.RecruitmentShortlist).filter(recruitment_service.RecruitmentShortlist.recruitment_request_id == request_id).first()
    if not s:
        return None
    target_college = db.query(College).filter(College.id == req.target_college_id).first() if req.target_college_id else None
    raw_cands = s.candidates
    if current_user.role == "college_admin":
        raw_cands = [
            c for c in raw_cands
            if c.student and c.student.college_id == current_user.college_id
        ]
    cands = [
        ShortlistCandidateResponse(
            id=c.id,
            shortlist_id=c.shortlist_id,
            student_id=c.student_id,
            student_name=c.student.full_name if c.student else "Student",
            student_email=c.student.email if c.student else "",
            college_name=c.student.college.name if (c.student and c.student.college) else None,
            domain_name=None,
            match_score=c.match_score,
            matched_skills=c.matched_skills or [],
            missing_skills=c.missing_skills or [],
            relevant_projects=c.relevant_projects or [],
            match_reasons=c.match_reasons or [],
            added_by=c.added_by,
            status=c.status,
            student_consent=c.student_consent,
            created_at=c.created_at,
        )
        for c in raw_cands
    ]
    return RecruitmentShortlistResponse(
        id=s.id,
        recruitment_request_id=s.recruitment_request_id,
        job_title=req.title,
        company_id=s.company_id,
        company_name=s.company.name if s.company else "Company",
        college_scope=req.college_scope,
        target_college_name=target_college.name if target_college else None,
        submitted_by_hr_id=s.submitted_by_hr_id,
        submitted_by_hr_name=s.submitted_by.full_name if s.submitted_by else "HR",
        status=s.status,
        admin_notes=s.admin_notes,
        submitted_at=s.submitted_at,
        reviewed_at=s.reviewed_at,
        reviewed_by_admin_id=s.reviewed_by_admin_id,
        candidates=cands,
    )


@router.get("/candidates/{student_id}/portfolio", response_model=CandidatePortfolioResponse)
def get_candidate_portfolio(
    student_id: int,
    request_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_hr_or_admin),
):
    """HR view candidate portfolio (Strictly authorized: requires approved shortlist status)."""
    return recruitment_service.get_candidate_portfolio_for_hr(db, student_id, current_user, request_id)


# Assessments
@router.post("/requests/{request_id}/assessments", response_model=AssessmentResponse)
def create_assessment(
    request_id: int,
    payload: AssessmentCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_hr),
):
    """HR creates assessment with external link (e.g. HackerRank) and candidate invites."""
    assm = recruitment_service.create_assessment(db, request_id, current_user, payload)
    req = recruitment_service.get_recruitment_request(db, request_id)
    comp = assm.company
    inv_res = [
        {
            "id": i.id,
            "student_id": i.student_id,
            "student_name": i.student.full_name if i.student else "Student",
            "student_email": i.student.email if i.student else "",
            "status": i.status,
            "invited_at": i.invited_at,
            "completed_at": i.completed_at,
        }
        for i in assm.invites
    ]
    return AssessmentResponse(
        id=assm.id,
        recruitment_request_id=assm.recruitment_request_id,
        job_title=req.title,
        company_name=comp.name if comp else "Company",
        title=assm.title,
        description=assm.description,
        external_url=assm.external_url,
        instructions=assm.instructions,
        deadline=assm.deadline,
        created_at=assm.created_at,
        invites=inv_res,
    )


@router.get("/requests/{request_id}/assessments", response_model=list[AssessmentResponse])
def list_assessments(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_hr_or_admin),
):
    """List assessments for a recruitment request."""
    req = recruitment_service.get_recruitment_request(db, request_id)
    recruitment_service.verify_request_access(db, req, current_user)
    items = recruitment_service.list_assessments(db, request_id)
    out = []
    for assm in items:
        raw_invites = assm.invites
        if current_user.role == "college_admin":
            raw_invites = [
                i for i in raw_invites
                if i.student and i.student.college_id == current_user.college_id
            ]
        inv_res = [
            {
                "id": i.id,
                "student_id": i.student_id,
                "student_name": i.student.full_name if i.student else "Student",
                "student_email": i.student.email if i.student else "",
                "status": i.status,
                "invited_at": i.invited_at,
                "completed_at": i.completed_at,
            }
            for i in raw_invites
        ]
        out.append(AssessmentResponse(
            id=assm.id,
            recruitment_request_id=assm.recruitment_request_id,
            job_title=req.title,
            company_name=assm.company.name if assm.company else "Company",
            title=assm.title,
            description=assm.description,
            external_url=assm.external_url,
            instructions=assm.instructions,
            deadline=assm.deadline,
            created_at=assm.created_at,
            invites=inv_res,
        ))
    return out


# Interviews
@router.post("/requests/{request_id}/interviews", response_model=InterviewResponse)
def schedule_interview(
    request_id: int,
    payload: InterviewCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_hr),
):
    """HR schedules an interview round with meeting link / physical location."""
    interview = recruitment_service.schedule_interview(db, request_id, current_user, payload)
    req = recruitment_service.get_recruitment_request(db, request_id)
    student = interview.student
    return InterviewResponse(
        id=interview.id,
        recruitment_request_id=interview.recruitment_request_id,
        job_title=req.title,
        company_id=interview.company_id,
        company_name=interview.company.name if interview.company else "Company",
        student_id=interview.student_id,
        student_name=student.full_name if student else "Student",
        student_email=student.email if student else "",
        scheduled_by_hr_id=interview.scheduled_by_hr_id,
        round_title=interview.round_title,
        interview_date=interview.interview_date,
        interview_time=interview.interview_time,
        mode=interview.mode,
        meeting_link_or_location=interview.meeting_link_or_location,
        instructions=interview.instructions,
        status=interview.status,
        created_at=interview.created_at,
        updated_at=interview.updated_at,
    )


@router.patch("/interviews/{interview_id}", response_model=InterviewResponse)
def update_interview(
    interview_id: int,
    payload: InterviewUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_hr),
):
    """HR reschedules, cancels, or updates interview."""
    interview = recruitment_service.update_interview(db, interview_id, current_user, payload)
    req = recruitment_service.get_recruitment_request(db, interview.recruitment_request_id)
    student = interview.student
    return InterviewResponse(
        id=interview.id,
        recruitment_request_id=interview.recruitment_request_id,
        job_title=req.title,
        company_id=interview.company_id,
        company_name=interview.company.name if interview.company else "Company",
        student_id=interview.student_id,
        student_name=student.full_name if student else "Student",
        student_email=student.email if student else "",
        scheduled_by_hr_id=interview.scheduled_by_hr_id,
        round_title=interview.round_title,
        interview_date=interview.interview_date,
        interview_time=interview.interview_time,
        mode=interview.mode,
        meeting_link_or_location=interview.meeting_link_or_location,
        instructions=interview.instructions,
        status=interview.status,
        created_at=interview.created_at,
        updated_at=interview.updated_at,
    )


@router.get("/requests/{request_id}/interviews", response_model=list[InterviewResponse])
def list_interviews(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_hr_or_admin),
):
    """List scheduled interviews for a recruitment request."""
    req = recruitment_service.get_recruitment_request(db, request_id)
    recruitment_service.verify_request_access(db, req, current_user)
    interviews = recruitment_service.list_interviews(db, request_id)
    if current_user.role == "college_admin":
        interviews = [
            itv for itv in interviews
            if itv.student and itv.student.college_id == current_user.college_id
        ]
    out = []
    for interview in interviews:
        student = interview.student
        out.append(InterviewResponse(
            id=interview.id,
            recruitment_request_id=interview.recruitment_request_id,
            job_title=req.title,
            company_id=interview.company_id,
            company_name=interview.company.name if interview.company else "Company",
            student_id=interview.student_id,
            student_name=student.full_name if student else "Student",
            student_email=student.email if student else "",
            scheduled_by_hr_id=interview.scheduled_by_hr_id,
            round_title=interview.round_title,
            interview_date=interview.interview_date,
            interview_time=interview.interview_time,
            mode=interview.mode,
            meeting_link_or_location=interview.meeting_link_or_location,
            instructions=interview.instructions,
            status=interview.status,
            created_at=interview.created_at,
            updated_at=interview.updated_at,
        ))
    return out


# ============================================================================
# 4. Student Recruitment Hub, Preparation Roadmap & Tailored Resume
# ============================================================================

@router.get("/student/dashboard", response_model=StudentRecruitmentDashboardResponse)
def get_student_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    """Student recruitment hub: shortlisted applications, upcoming assessments, interviews."""
    data = recruitment_service.get_student_recruitment_dashboard(db, current_user)
    upcoming_interviews_res = [
        InterviewResponse(
            id=itv.id,
            recruitment_request_id=itv.recruitment_request_id,
            job_title=itv.recruitment_request.title if itv.recruitment_request else "Job",
            company_id=itv.company_id,
            company_name=itv.company.name if itv.company else "Company",
            student_id=itv.student_id,
            student_name=current_user.full_name,
            student_email=current_user.email,
            scheduled_by_hr_id=itv.scheduled_by_hr_id,
            round_title=itv.round_title,
            interview_date=itv.interview_date,
            interview_time=itv.interview_time,
            mode=itv.mode,
            meeting_link_or_location=itv.meeting_link_or_location,
            instructions=itv.instructions,
            status=itv.status,
            created_at=itv.created_at,
            updated_at=itv.updated_at,
        )
        for itv in data["upcoming_interviews"]
    ]
    return StudentRecruitmentDashboardResponse(
        shortlisted_jobs=data["shortlisted_jobs"],
        upcoming_assessments=data["upcoming_assessments"],
        upcoming_interviews=upcoming_interviews_res,
    )


@router.get("/student/jobs/{request_id}/preparation-roadmap", response_model=StudentPreparationRoadmapResponse)
def get_student_preparation_roadmap(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    """Get personalized, JD-grounded preparation roadmap for a shortlisted job."""
    req = recruitment_service.verify_student_shortlist_access(db, current_user, request_id)
    prep = recruitment_service.get_or_create_student_preparation(db, current_user, request_id)
    company = req.company
    roadmap = prep.roadmap or {}

    cand = db.execute(
        select(ShortlistCandidate).where(
            ShortlistCandidate.student_id == current_user.id,
            ShortlistCandidate.recruitment_request_id == request_id,
            ShortlistCandidate.status == "approved",
        )
    ).first()
    cand_obj = cand[0] if cand else None
    match_score = cand_obj.match_score if cand_obj and cand_obj.match_score else 85.0

    return StudentPreparationRoadmapResponse(
        recruitment_request_id=request_id,
        job_title=req.title,
        company_name=company.name if company else "Company",
        match_score=match_score,
        deadline=roadmap.get("deadline"),
        is_deadline_flexible=roadmap.get("is_deadline_flexible", True),
        overall_strategy=roadmap.get("overall_strategy", ""),
        skill_gaps=roadmap.get("skill_gaps", {"learn": [], "strengthen": [], "revision": []}),
        modules=roadmap.get("modules", []),
        roadmap=roadmap,
        checklist_state=prep.checklist_state or {},
        resume_approved_by_student=prep.resume_approved_by_student,
    )


@router.post("/student/jobs/{request_id}/roadmap/generate", response_model=StudentPreparationRoadmapResponse)
def regenerate_student_roadmap(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    """Regenerate personalized, JD-grounded preparation roadmap based on latest student progress."""
    req = recruitment_service.verify_student_shortlist_access(db, current_user, request_id)
    roadmap_data = recruitment_service.generate_preparation_roadmap(db, current_user, request_id)
    prep = recruitment_service.get_or_create_student_preparation(db, current_user, request_id)
    prep.roadmap = roadmap_data
    db.commit()
    db.refresh(prep)
    company = req.company
    cand = db.execute(
        select(ShortlistCandidate).where(
            ShortlistCandidate.student_id == current_user.id,
            ShortlistCandidate.recruitment_request_id == request_id,
            ShortlistCandidate.status == "approved",
        )
    ).first()
    cand_obj = cand[0] if cand else None
    match_score = cand_obj.match_score if cand_obj and cand_obj.match_score else 85.0

    return StudentPreparationRoadmapResponse(
        recruitment_request_id=request_id,
        job_title=req.title,
        company_name=company.name if company else "Company",
        match_score=match_score,
        deadline=roadmap_data.get("deadline"),
        is_deadline_flexible=roadmap_data.get("is_deadline_flexible", True),
        overall_strategy=roadmap_data.get("overall_strategy", ""),
        skill_gaps=roadmap_data.get("skill_gaps", {"learn": [], "strengthen": [], "revision": []}),
        modules=roadmap_data.get("modules", []),
        roadmap=roadmap_data,
        checklist_state=prep.checklist_state or {},
        resume_approved_by_student=prep.resume_approved_by_student,
    )


@router.put("/student/jobs/{request_id}/checklist")
def update_student_checklist(
    request_id: int,
    payload: ChecklistUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    """Update interactive preparation checklist progress."""
    recruitment_service.update_student_checklist(db, current_user, request_id, payload.checklist_state)
    return {"success": True, "checklist_state": payload.checklist_state}


@router.get("/student/jobs/{request_id}/tailored-resume", response_model=StudentTailoredResumeResponse)
def get_student_tailored_resume(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    """Get strictly factual, JD-tailored resume highlighting verified student achievements."""
    data = recruitment_service.get_student_tailored_resume(db, current_user, request_id)
    return StudentTailoredResumeResponse(**data)


@router.post("/student/jobs/{request_id}/resume/generate", response_model=StudentTailoredResumeResponse)
def generate_student_resume(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    """Regenerate tailored resume strictly grounded in student's verified profile and projects."""
    data = recruitment_service.generate_jd_tailored_resume(db, current_user, request_id)
    return StudentTailoredResumeResponse(**data)


@router.put("/student/jobs/{request_id}/resume", response_model=StudentTailoredResumeResponse)
def update_student_resume(
    request_id: int,
    payload: ResumeUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    """Update and persist student manual edits to their JD-tailored resume."""
    data = recruitment_service.update_student_tailored_resume(db, current_user, request_id, payload)
    return StudentTailoredResumeResponse(**data)


@router.post("/student/jobs/{request_id}/resume/regenerate-section", response_model=StudentTailoredResumeResponse)
def regenerate_student_resume_section(
    request_id: int,
    payload: ResumeRegenerateSectionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    """Regenerate a specific section while strictly preserving student edits in other sections."""
    data = recruitment_service.regenerate_resume_section(db, current_user, request_id, payload.section, payload.custom_instruction)
    return StudentTailoredResumeResponse(**data)


@router.post("/student/jobs/{request_id}/resume/external-item", response_model=StudentTailoredResumeResponse)
def add_student_resume_external_item(
    request_id: int,
    payload: ResumeExternalItem,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    """Append student external experience/project (strictly flagged verified: false)."""
    data = recruitment_service.add_resume_external_item(db, current_user, request_id, payload)
    return StudentTailoredResumeResponse(**data)


@router.post("/student/jobs/{request_id}/approve-resume")
def approve_student_resume(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    """Student provides explicit consent/approval for tailored resume."""
    recruitment_service.approve_student_resume(db, current_user, request_id)
    return {"success": True, "approved": True}


# ============================================================================
# P1: Learn & Practice + Project Defense
# ============================================================================

@router.get("/student/jobs/{request_id}/topics/{topic_key}", response_model=TopicLearningModuleResponse)
def get_topic_module(
    request_id: int,
    topic_key: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    """Fetch deep concept explanation, visual flow diagram, exercises, and interview Q&A for a JD skill."""
    return recruitment_service.get_topic_learning_module(db, current_user, request_id, topic_key)


@router.post("/student/jobs/{request_id}/practice/submit", response_model=PracticeEvaluationResponse)
def submit_practice(
    request_id: int,
    payload: PracticeSubmissionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    """Submit code or scenario response for automated grading, feedback, and progress tracking."""
    return recruitment_service.evaluate_practice_attempt(db, current_user, request_id, payload)


@router.get("/student/jobs/{request_id}/project-defense", response_model=StudentProjectDefenseListResponse)
def get_project_defense(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    """Retrieve structured project defense guides grounded in the student's authentic capstone projects."""
    guides = recruitment_service.get_project_defense_guide(db, current_user, request_id)
    return StudentProjectDefenseListResponse(projects=guides)


# ============================================================================
# P2: Mock Interview Simulator Engine
# ============================================================================

@router.post("/student/jobs/{request_id}/mock-interview/start", response_model=MockInterviewSessionResponse)
def start_mock_interview_session(
    request_id: int,
    round_type: str = Query("technical", pattern="^(technical|scenario|project_defense|hr)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    """Start an interactive, round-based JD-specific mock interview session."""
    session = recruitment_service.start_mock_interview(db, current_user, request_id, round_type)
    return MockInterviewSessionResponse(
        session_id=session.id,
        recruitment_request_id=session.recruitment_request_id,
        round_type=session.round_type,
        status=session.status,
        questions=session.questions,
        answers=session.answers,
        evaluations=session.evaluations,
        total_score=session.total_score,
        overall_feedback=session.overall_feedback,
        created_at=session.created_at,
    )


@router.post("/student/jobs/{request_id}/mock-interview/submit", response_model=MockInterviewAnswerEvaluation)
def submit_mock_interview_answer(
    request_id: int,
    payload: MockInterviewSubmitRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    """Submit answer to a mock interview question and get comprehensive 4-dimension evaluation."""
    return recruitment_service.evaluate_mock_interview_answer(
        db, current_user, payload.session_id, payload, request_id=request_id
    )


@router.get("/student/jobs/{request_id}/mock-interview/{session_id}", response_model=MockInterviewSessionResponse)
def get_mock_interview(
    request_id: int,
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    """Retrieve full mock interview session state, questions, answers, and evaluations."""
    session = recruitment_service.get_mock_interview_session(
        db, current_user, session_id, request_id=request_id
    )
    return MockInterviewSessionResponse(
        session_id=session.id,
        recruitment_request_id=session.recruitment_request_id,
        round_type=session.round_type,
        status=session.status,
        questions=session.questions,
        answers=session.answers,
        evaluations=session.evaluations,
        total_score=session.total_score,
        overall_feedback=session.overall_feedback,
        created_at=session.created_at,
    )
