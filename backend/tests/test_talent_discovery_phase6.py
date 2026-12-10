"""Unit and integration test suite for OpportunityAI Phase 6: Talent Discovery & Hiring Workflows."""

from datetime import datetime, timezone, timedelta
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models.user import User
from app.models.profile import Profile
from app.models.domain import Domain
from app.models.college import College
from app.models.company import Company, JobPosting, CandidateApplication, CandidateInvitation
from app.models.project import ProjectTemplate, StudentProject, ProjectCredential
from app.models.understanding import ConceptUnderstandingRecord
from app.models.curriculum import CurriculumWeek, CurriculumDay, Concept
from app.schemas.talent import CompanyCreate, JobPostingCreate, CandidateInvitationCreate
from app.services.talent_discovery_service import TalentDiscoveryService


@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()

    # Seed Domain, College, Employer User and Student Users
    domain = Domain(id=1, name="Java Developer", description="Java track", version_tag="v1")
    college = College(id=1, name="BITS Pilani", city="Pilani", college_code="BITS01")

    employer = User(
        id=401,
        email="recruiter@techcorp.com",
        hashed_password="pw",
        role="employer",
        full_name="Alex Recruiter",
    )
    student1 = User(
        id=501,
        email="coder1@bits.ac.in",
        hashed_password="pw",
        role="student",
        full_name="Vikram Seth",
        college_id=1,
    )
    student2 = User(
        id=502,
        email="coder2@bits.ac.in",
        hashed_password="pw",
        role="student",
        full_name="Ananya Roy",
        college_id=1,
    )

    prof1 = Profile(
        user_id=501,
        college_name="BITS Pilani",
        course="Computer Science",
        year_of_study=4,
        skills=["Java", "Spring Boot"],
        interests=["Cloud"],
        target_role="Java Backend Engineer",
        hours_per_week=20,
    )

    session.add_all([domain, college, employer, student1, student2, prof1])
    session.commit()

    yield session

    session.close()


def test_company_and_job_posting_creation(db_session):
    """Verify company registration and job posting creation."""
    comp_data = CompanyCreate(
        name="Apex Cloud Systems",
        slug="apex-cloud",
        website="https://apexcloud.example.com",
        industry="Cloud Infrastructure",
        description="High throughput distributed cloud solutions.",
    )
    company = TalentDiscoveryService.create_company(db=db_session, payload=comp_data, user_id=401)
    assert company.id is not None
    assert company.name == "Apex Cloud Systems"

    job_data = JobPostingCreate(
        title="Junior Distributed Systems Engineer",
        slug="jr-systems-engineer",
        domain_id=1,
        description="Build high reliability microservices in Java.",
        required_skills=["Java", "Concurrency", "Docker"],
        minimum_cui=0.80,
        minimum_completed_projects=1,
        requires_verified_credentials=True,
    )
    job = TalentDiscoveryService.create_job_posting(db=db_session, company_id=company.id, payload=job_data)
    assert job.id is not None
    assert job.company_id == company.id
    assert job.requires_verified_credentials is True


def test_evidence_backed_candidate_search(db_session):
    """Verify talent search strictly filters candidates by genuine CUI evidence and credentials."""
    now = datetime.now(timezone.utc)

    week = CurriculumWeek(id=1, domain_id=1, week_number=1, title="Java Concurrency", goal="Threading")
    day = CurriculumDay(id=1, week_id=1, day_number=1, title="Day 1", goal="Goal")
    concept = Concept(id="c_java_concurrency", day_id=1, order_index=1, title="Java Concurrency")
    db_session.add_all([week, day, concept])

    # Student 501: High CUI (0.88), completed project, verified credential
    rec1 = ConceptUnderstandingRecord(
        user_id=501,
        concept_id="c_java_concurrency",
        cui=0.88,
        mastery_status="VERIFIED_MASTERED",
    )
    template = ProjectTemplate(
        id=1,
        domain_id=1,
        title="Java Key-Value Store",
        slug="java-kv",
        summary="Summary",
        problem_statement="Problem",
        prerequisites=[],
        milestones=[],
        rubrics={},
        defense_questions=[],
        version=1,
        test_suite_version="v1.0.0",
    )
    proj1 = StudentProject(id=301, user_id=501, template_id=1, status="COMPLETED", workspace_version=1)
    cred1 = ProjectCredential(
        credential_id="cred-search-1",
        student_project_id=301,
        key_id="k1",
        project_template_version=1,
        test_suite_version="v1.0.0",
        user_public_id="u_501",
        evidence_digest="d1",
        test_results_digest="d2",
        rubric_evidence_digest="d3",
        verification_tier="PRODUCTION",
        canonical_payload="{}",
        hmac_signature="sig",
        issued_at=now,
        expires_at=now + timedelta(days=365),
    )

    # Student 502: Lower CUI (0.55), no completed projects
    rec2 = ConceptUnderstandingRecord(
        user_id=502,
        concept_id="c_java_concurrency",
        cui=0.55,
        mastery_status="STRUGGLING",
    )

    db_session.add_all([rec1, template, proj1, cred1, rec2])
    db_session.commit()

    # Query with minimum CUI >= 0.80 and requires_credentials=True
    search_resp = TalentDiscoveryService.search_candidates(
        db=db_session,
        domain_id=1,
        minimum_cui=0.80,
        requires_credentials=True,
    )

    assert search_resp.total_matches == 1
    matched = search_resp.candidates[0]
    assert matched.user_id == 501
    assert matched.full_name == "Vikram Seth"
    assert matched.overall_cui == 0.88
    assert matched.credentials_count == 1
    assert matched.completed_projects_count == 1
    assert matched.readiness_score >= 55.0


def test_job_application_snapshot_preservation(db_session):
    """Verify application captures immutable snapshot of student CUI and credentials."""
    # Seed company & job
    comp = Company(
        id=1,
        name="CloudCorp",
        slug="cloudcorp",
        website="https://cloudcorp.com",
        industry="Tech",
        description="Cloud",
    )
    job = JobPosting(
        id=1,
        company_id=1,
        title="Software Engineer",
        slug="swe-1",
        description="SWE",
        required_skills=["Java"],
        status="active",
    )
    rec = ConceptUnderstandingRecord(
        user_id=501,
        concept_id="c_jvm",
        cui=0.85,
        mastery_status="VERIFIED_MASTERED",
    )
    db_session.add_all([comp, job, rec])
    db_session.commit()

    app = TalentDiscoveryService.apply_to_job(
        db=db_session,
        user_id=501,
        job_posting_id=1,
        cover_note="Excited to apply with verified distributed systems credentials.",
    )

    assert app.job_posting_id == 1
    assert app.user_id == 501
    assert app.student_cui_snapshot == 0.85
    assert app.status == "applied"

    # Duplicate application check
    with pytest.raises(ValueError, match="already submitted an application"):
        TalentDiscoveryService.apply_to_job(
            db=db_session,
            user_id=501,
            job_posting_id=1,
            cover_note="Trying again",
        )


def test_candidate_invitation(db_session):
    """Verify employers can invite qualified candidates with formal tracking."""
    comp = Company(
        id=2,
        name="DataScale Inc",
        slug="datascale",
        website="https://datascale.com",
        industry="Analytics",
        description="Big Data",
    )
    job = JobPosting(
        id=2,
        company_id=2,
        title="Data Platform Engineer",
        slug="data-platform",
        description="Build pipelines",
        required_skills=["Python"],
        status="active",
    )
    db_session.add_all([comp, job])
    db_session.commit()

    inv_req = CandidateInvitationCreate(
        company_id=2,
        job_posting_id=2,
        student_id=501,
        message="Your verified Key-Value Store project aligns perfectly with our team's work. We invite you to an interview.",
    )
    inv = TalentDiscoveryService.invite_candidate(db=db_session, payload=inv_req)

    assert inv.company_id == 2
    assert inv.company_name == "DataScale Inc"
    assert inv.job_title == "Data Platform Engineer"
    assert inv.student_id == 501
    assert inv.status == "pending"
    assert "Key-Value Store" in inv.invitation_message
