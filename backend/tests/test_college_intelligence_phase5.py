"""Unit and integration test suite for OpportunityAI Phase 5: Academic Intelligence & College Workflows."""

from datetime import datetime, timezone, timedelta
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models.user import User
from app.models.college import College
from app.models.domain import Domain
from app.models.curriculum import CurriculumWeek, CurriculumDay, Concept
from app.models.understanding import (
    ConceptUnderstandingRecord,
    StudentMisconceptionLog,
    UnderstandingAttemptHistory,
)
from app.models.project import ProjectTemplate, StudentProject, ProjectCredential
from app.services.academic_intelligence_service import AcademicIntelligenceService


@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()

    # Seed College
    college = College(
        id=1,
        name="Vellore Institute of Technology",
        city="Vellore",
        college_code="VIT001",
        status="active",
    )
    # Seed Domain
    domain = Domain(id=1, name="Java Developer", description="Java track", version_tag="v1")

    # Seed Students in College 1
    s1 = User(
        id=301,
        email="student1@vit.ac.in",
        hashed_password="pw",
        role="student",
        full_name="Rohan Verma",
        college_id=1,
    )
    s2 = User(
        id=302,
        email="student2@vit.ac.in",
        hashed_password="pw",
        role="student",
        full_name="Priya Sharma",
        college_id=1,
    )
    s3 = User(
        id=303,
        email="student3@vit.ac.in",
        hashed_password="pw",
        role="student",
        full_name="Amit Patel",
        college_id=1,
    )

    session.add_all([college, domain, s1, s2, s3])
    session.commit()

    yield session

    session.close()


def test_cohort_health_summary(db_session):
    """Verify cohort health metrics correctly aggregate enrolled students, CUI, and projects."""
    now = datetime.now(timezone.utc)

    # Student 1 has high mastery and completed a project
    rec1 = ConceptUnderstandingRecord(
        user_id=301,
        concept_id="c_java_oop",
        cui=0.88,
        mastery_status="VERIFIED_MASTERED",
    )
    # Student 2 is struggling
    rec2 = ConceptUnderstandingRecord(
        user_id=302,
        concept_id="c_java_oop",
        cui=0.55,
        mastery_status="STRUGGLING",
    )
    # Recent attempt for active status
    attempt1 = UnderstandingAttemptHistory(
        user_id=301,
        concept_id="c_java_oop",
        attempt_type="transfer",
        score=0.90,
        passed=True,
        submission_payload={},
        feedback_details={},
        attempted_at=now - timedelta(days=2),
    )

    template = ProjectTemplate(
        id=1,
        domain_id=1,
        title="Java Microservice",
        slug="java-microservice",
        summary="Summary",
        problem_statement="Problem",
        prerequisites=[],
        milestones=[],
        rubrics={},
        defense_questions=[],
        version=1,
        test_suite_version="v1.0.0",
    )
    proj = StudentProject(
        id=101,
        user_id=301,
        template_id=1,
        status="COMPLETED",
        workspace_version=1,
    )
    cred = ProjectCredential(
        credential_id="cred-vit-1",
        student_project_id=101,
        key_id="k1",
        project_template_version=1,
        test_suite_version="v1.0.0",
        user_public_id="u_301",
        evidence_digest="d1",
        test_results_digest="d2",
        rubric_evidence_digest="d3",
        verification_tier="PRODUCTION",
        canonical_payload="{}",
        hmac_signature="sig",
        issued_at=now,
        expires_at=now + timedelta(days=365),
    )

    db_session.add_all([rec1, rec2, attempt1, template, proj, cred])
    db_session.commit()

    health = AcademicIntelligenceService.get_cohort_health_summary(db=db_session, college_id=1)

    assert health.college_id == 1
    assert health.total_students == 3
    assert health.active_students_7d >= 1
    assert health.average_cui == round((0.88 + 0.55) / 2.0, 4)
    assert health.mastery_rate_pct == 50.0  # 1 out of 2 records is VERIFIED_MASTERED
    assert health.completed_projects_count == 1
    assert health.credentials_issued_count == 1


def test_concept_bottlenecks_detection(db_session):
    """Verify detection of concept bottlenecks where students are struggling with cognitive traps."""
    week = CurriculumWeek(id=1, domain_id=1, week_number=1, title="Java Fundamentals", goal="Core")
    day = CurriculumDay(id=1, week_id=1, day_number=1, title="OOP Day", goal="OOP")
    concept = Concept(id="java_polymorphism", day_id=1, order_index=1, title="Dynamic Polymorphism")
    db_session.add_all([week, day, concept])

    # 2 out of 3 students are struggling on java_polymorphism (66.7%)
    r1 = ConceptUnderstandingRecord(
        user_id=301, concept_id="java_polymorphism", cui=0.50, mastery_status="STRUGGLING"
    )
    r2 = ConceptUnderstandingRecord(
        user_id=302, concept_id="java_polymorphism", cui=0.48, mastery_status="STRUGGLING"
    )

    # Log cognitive traps
    m1 = StudentMisconceptionLog(
        user_id=301, concept_id="java_polymorphism", misconception_code="JAVA_METHOD_HIDING_CONFUSION"
    )
    m2 = StudentMisconceptionLog(
        user_id=302, concept_id="java_polymorphism", misconception_code="JAVA_METHOD_HIDING_CONFUSION"
    )

    db_session.add_all([r1, r2, m1, m2])
    db_session.commit()

    bottlenecks_resp = AcademicIntelligenceService.get_concept_bottlenecks(db=db_session, college_id=1)

    assert bottlenecks_resp.total_bottlenecks >= 1
    item = bottlenecks_resp.items[0]
    assert item.concept_id == "java_polymorphism"
    assert item.struggling_students_count == 2
    assert item.struggling_percentage == 66.7
    assert "JAVA_METHOD_HIDING_CONFUSION" in item.top_misconceptions
    assert "Host faculty walkthrough" in item.recommended_pedagogical_action


def test_at_risk_students_early_warning(db_session):
    """Verify at-risk student classification into HIGH, MEDIUM, and LOW risk categories."""
    # Student 302: multiple struggling concepts -> HIGH risk
    r1 = ConceptUnderstandingRecord(user_id=302, concept_id="c1", cui=0.40, mastery_status="STRUGGLING")
    r2 = ConceptUnderstandingRecord(user_id=302, concept_id="c2", cui=0.45, mastery_status="STRUGGLING")

    # Student 303: 1 struggling concept -> MEDIUM risk
    r3 = ConceptUnderstandingRecord(user_id=303, concept_id="c1", cui=0.58, mastery_status="STRUGGLING")

    # Student 301: all mastered -> LOW risk
    r4 = ConceptUnderstandingRecord(user_id=301, concept_id="c1", cui=0.90, mastery_status="VERIFIED_MASTERED")

    db_session.add_all([r1, r2, r3, r4])
    db_session.commit()

    at_risk_resp = AcademicIntelligenceService.get_at_risk_students(db=db_session, college_id=1)

    assert at_risk_resp.high_risk_count == 1
    assert at_risk_resp.medium_risk_count == 1
    assert at_risk_resp.low_risk_count == 1

    # First student in sorted list should be HIGH risk
    assert at_risk_resp.students[0].risk_level == "HIGH"
    assert at_risk_resp.students[0].user_id == 302
    assert "Schedule faculty 1-on-1" in at_risk_resp.students[0].recommended_intervention


def test_placement_readiness_scoring(db_session):
    """Verify placement readiness formula evaluates CUI, projects, and mastery."""
    now = datetime.now(timezone.utc)

    # Student 301: CUI = 0.90, 2 completed projects, 4 mastered concepts
    r1 = ConceptUnderstandingRecord(user_id=301, concept_id="c1", cui=0.90, mastery_status="VERIFIED_MASTERED")
    r2 = ConceptUnderstandingRecord(user_id=301, concept_id="c2", cui=0.90, mastery_status="VERIFIED_MASTERED")
    r3 = ConceptUnderstandingRecord(user_id=301, concept_id="c3", cui=0.90, mastery_status="VERIFIED_MASTERED")
    r4 = ConceptUnderstandingRecord(user_id=301, concept_id="c4", cui=0.90, mastery_status="VERIFIED_MASTERED")

    template = ProjectTemplate(
        id=1,
        domain_id=1,
        title="Microservice",
        slug="ms-1",
        summary="S",
        problem_statement="P",
        prerequisites=[],
        milestones=[],
        rubrics={},
        defense_questions=[],
        version=1,
        test_suite_version="v1.0.0",
    )
    proj1 = StudentProject(id=201, user_id=301, template_id=1, status="COMPLETED", workspace_version=1)
    proj2 = StudentProject(id=202, user_id=301, template_id=1, status="COMPLETED", workspace_version=1)
    cred1 = ProjectCredential(
        credential_id="cred-p1",
        student_project_id=201,
        key_id="k1",
        project_template_version=1,
        test_suite_version="v1.0.0",
        user_public_id="u_301",
        evidence_digest="d1",
        test_results_digest="d2",
        rubric_evidence_digest="d3",
        verification_tier="PRODUCTION",
        canonical_payload="{}",
        hmac_signature="sig",
        issued_at=now,
        expires_at=now + timedelta(days=365),
    )

    db_session.add_all([r1, r2, r3, r4, template, proj1, proj2, cred1])
    db_session.commit()

    readiness = AcademicIntelligenceService.get_placement_readiness(db=db_session, college_id=1)

    assert readiness.college_id == 1
    # Candidate 301 should score high (0.90*40 + 35 + 25 = 96.0)
    top_candidate = readiness.candidates[0]
    assert top_candidate.user_id == 301
    assert top_candidate.readiness_score >= 80.0
    assert readiness.ready_count >= 1
