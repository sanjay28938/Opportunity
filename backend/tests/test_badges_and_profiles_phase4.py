"""Unit and integration test suite for OpportunityAI Phase 4: Recognition, Badges and Competency Profiles."""

from datetime import datetime, timezone, timedelta
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models.user import User
from app.models.profile import Profile
from app.models.domain import Domain
from app.models.badge import Badge, UserBadge
from app.models.project import ProjectTemplate, StudentProject, ProjectCredential
from app.models.understanding import ConceptUnderstandingRecord
from app.models.curriculum import CurriculumWeek, CurriculumDay, Concept
from app.services.badge_service import BadgeService


@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()

    # Seed baseline users
    student = User(
        id=201,
        email="profile_student@example.com",
        hashed_password="test_hash",
        role="student",
        full_name="Grace Hopper",
    )
    admin = User(
        id=999,
        email="head_admin@example.com",
        hashed_password="admin_hash",
        role="head_admin",
        full_name="System Head Admin",
    )
    profile = Profile(
        user_id=201,
        college_name="IIT Bombay",
        course="Computer Science",
        year_of_study=3,
        skills=["Python", "Java", "Docker"],
        interests=["Distributed Systems"],
        target_role="Backend Engineer",
        hours_per_week=20,
    )
    domain1 = Domain(id=1, name="Java Developer", description="Java track", version_tag="v1")
    domain2 = Domain(id=2, name="Python Developer", description="Python track", version_tag="v1")

    session.add_all([student, admin, profile, domain1, domain2])
    session.commit()

    yield session

    session.close()


def test_seed_default_badges_and_catalog(db_session):
    """Verify that badge seeding creates canonical non-cryptographic appreciation badges."""
    BadgeService.seed_default_badges(db_session)

    badges = db_session.query(Badge).all()
    assert len(badges) >= 6

    slugs = {b.slug for b in badges}
    assert "project_first_step" in slugs
    assert "project_master" in slugs
    assert "cui_high_achiever" in slugs
    assert "head_admin_fellow" in slugs

    # Strict invariant: All platform achievement badges must be explicitly is_cryptographic=False
    for b in badges:
        assert b.is_cryptographic is False


def test_evaluate_and_award_project_badges(db_session):
    """Verify automated badge awarding when completing practical projects."""
    template = ProjectTemplate(
        id=1,
        domain_id=1,
        title="Key-Value Store",
        slug="java-kv-store",
        summary="Build a persistent key-value store in Java",
        problem_statement="Build an append-only log backed key value store",
        prerequisites=["d1_w1d1_c1"],
        milestones=[{"milestone_id": "m1"}],
        rubrics={"architecture": 1.0},
        defense_questions=["Explain WAL"],
        version=1,
        test_suite_version="v1.0.0",
    )
    db_session.add(template)
    db_session.commit()

    # Initial check: 0 projects -> 0 badges awarded
    awarded = BadgeService.evaluate_and_award_badges(db_session, user_id=201)
    assert len(awarded) == 0

    # Add 1 completed project
    proj1 = StudentProject(
        user_id=201,
        template_id=1,
        status="COMPLETED",
        workspace_version=1,
        current_milestone_index=1,
    )
    db_session.add(proj1)
    db_session.commit()

    awarded1 = BadgeService.evaluate_and_award_badges(db_session, user_id=201)
    assert len(awarded1) == 1
    assert awarded1[0].badge.slug == "project_first_step"

    # Idempotent re-evaluation
    awarded_idempotent = BadgeService.evaluate_and_award_badges(db_session, user_id=201)
    assert len(awarded_idempotent) == 0


def test_evaluate_high_cui_badge(db_session):
    """Verify CUI >= 0.90 unlocks the Cognitive Mastery badge."""
    rec = ConceptUnderstandingRecord(
        user_id=201,
        concept_id="c_python_generators",
        cui=0.92,
        transfer_score=0.95,
        debug_score=0.90,
        prediction_score=0.90,
        retention_score=0.92,
        mastery_status="VERIFIED_MASTERED",
    )
    db_session.add(rec)
    db_session.commit()

    awarded = BadgeService.evaluate_and_award_badges(db_session, user_id=201)
    badge_slugs = [ub.badge.slug for ub in awarded]
    assert "cui_high_achiever" in badge_slugs


def test_award_admin_distinction_badge(db_session):
    """Verify head-admin can manually confer fellowship distinction."""
    ub = BadgeService.award_admin_badge(
        db=db_session,
        user_id=201,
        badge_slug="head_admin_fellow",
        admin_user_id=999,
        reason="Exceptional architectural contributions in peer code reviews.",
    )

    assert ub.badge.slug == "head_admin_fellow"
    assert ub.awarded_by_user_id == 999
    assert "Exceptional architectural" in ub.award_reason
    assert ub.extra_metadata.get("awarded_by_admin") is True


def test_synthesize_student_competency_profile(db_session):
    """Verify comprehensive student competency profile synthesizes CUI, vectors, badges, and credentials."""
    # 1. Add understanding records
    week = CurriculumWeek(id=1, domain_id=1, week_number=1, title="Java Core", goal="Core")
    day = CurriculumDay(id=1, week_id=1, day_number=1, title="Day 1", goal="G1")
    c1 = Concept(id="jvm_memory", day_id=1, order_index=1, title="JVM Memory")
    db_session.add_all([week, day, c1])

    rec = ConceptUnderstandingRecord(
        user_id=201,
        concept_id="jvm_memory",
        cui=0.86,
        transfer_score=0.85,
        debug_score=0.90,
        prediction_score=0.80,
        retention_score=0.88,
        mastery_status="VERIFIED_MASTERED",
    )
    db_session.add(rec)

    # 2. Add student project and HMAC verified project credential
    template = ProjectTemplate(
        id=2,
        domain_id=1,
        title="Key-Value Store",
        slug="java-kv-store-2",
        summary="Build a persistent key-value store in Java",
        problem_statement="Problem statement...",
        prerequisites=["jvm_memory"],
        milestones=[{"milestone_id": "m1"}],
        rubrics={"architecture": 1.0},
        defense_questions=["Explain WAL"],
        version=1,
        test_suite_version="v1.0.0",
    )
    db_session.add(template)

    proj = StudentProject(
        id=10,
        user_id=201,
        template_id=2,
        status="COMPLETED",
        workspace_version=1,
        current_milestone_index=1,
    )
    db_session.add(proj)

    cred = ProjectCredential(
        credential_id="cred-sec-101",
        student_project_id=10,
        key_id="key1",
        project_template_version=1,
        test_suite_version="v1.0.0",
        user_public_id="usr_201",
        evidence_digest="sha256:abc",
        test_results_digest="sha256:def",
        rubric_evidence_digest="sha256:123",
        verification_tier="PRODUCTION",
        canonical_payload="{}",
        hmac_signature="sig123",
        issued_at=datetime.now(timezone.utc),
        expires_at=datetime.now(timezone.utc) + timedelta(days=365),
    )
    db_session.add(cred)
    db_session.commit()

    profile_resp = BadgeService.get_student_competency_profile(db=db_session, user_id=201)

    assert profile_resp.user_id == 201
    assert profile_resp.full_name == "Grace Hopper"
    assert profile_resp.college_name == "IIT Bombay"
    assert profile_resp.overall_cui == 0.86
    assert profile_resp.vector_averages.transfer == 0.85
    assert profile_resp.vector_averages.debug == 0.90
    assert profile_resp.vector_averages.prediction == 0.80
    assert profile_resp.vector_averages.retention == 0.88
    assert len(profile_resp.domains) == 2

    # Verify credentials list has the cryptographic credential
    assert profile_resp.verified_credentials_count == 1
    assert profile_resp.credentials[0]["credential_id"] == "cred-sec-101"
    assert profile_resp.credentials[0]["is_cryptographic"] is True

    # Badges must all be non-cryptographic
    for b in profile_resp.badges:
        assert b.badge.is_cryptographic is False
