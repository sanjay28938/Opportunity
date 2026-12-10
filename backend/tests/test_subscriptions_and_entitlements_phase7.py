"""Unit and integration test suite for OpportunityAI Phase 7: Access, Subscriptions & Learning Packages."""

from datetime import datetime, timezone, timedelta
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models.user import User
from app.models.college import College
from app.models.subscription import (
    SubscriptionTier,
    UserSubscription,
    CollegeLicensePackage,
    EntitlementAccessLog,
)
from app.schemas.subscription import CollegePackageCreate
from app.services.subscription_service import SubscriptionService


@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()

    college = College(id=1, name="NIT Trichy", city="Trichy", college_code="NITT01")
    student = User(
        id=601,
        email="sub_student@nitt.edu",
        hashed_password="pw",
        role="student",
        full_name="Kavita Krishnan",
        college_id=1,
    )
    admin = User(
        id=999,
        email="sysadmin@oppai.com",
        hashed_password="pw",
        role="head_admin",
        full_name="Platform Sysadmin",
    )
    session.add_all([college, student, admin])
    session.commit()

    yield session

    session.close()


def test_default_subscription_tier_seeding(db_session):
    """Verify that default platform tiers (FREE, STUDENT_PRO, COLLEGE_INSTITUTIONAL, ENTERPRISE_PARTNER) are seeded."""
    SubscriptionService.seed_default_tiers(db_session)

    tiers = db_session.query(SubscriptionTier).all()
    assert len(tiers) >= 4

    tier_codes = {t.code for t in tiers}
    assert "FREE" in tier_codes
    assert "STUDENT_PRO" in tier_codes
    assert "COLLEGE_INSTITUTIONAL" in tier_codes
    assert "ENTERPRISE_PARTNER" in tier_codes

    free_tier = next(t for t in tiers if t.code == "FREE")
    assert free_tier.accessible_domains == [1, 2]
    assert free_tier.can_run_practical_projects is False

    pro_tier = next(t for t in tiers if t.code == "STUDENT_PRO")
    assert pro_tier.accessible_domains == [1, 2, 3, 4]
    assert pro_tier.can_run_practical_projects is True
    assert pro_tier.can_issue_credentials is True


def test_free_tier_entitlement_restrictions(db_session):
    """Verify Free tier restricts access to domains 3 and 4 and practical project sandbox."""
    # User defaults to FREE tier
    status = SubscriptionService.get_user_subscription_status(db=db_session, user_id=601)
    assert status.tier_code in ("FREE", "COLLEGE_INSTITUTIONAL")

    # Force free tier subscription
    SubscriptionService.assign_subscription(db=db_session, user_id=601, tier_code="FREE")

    # Domain 1 (Java): allowed
    d1_allowed, _ = SubscriptionService.check_domain_entitlement(db=db_session, user_id=601, domain_id=1)
    assert d1_allowed is True

    # Domain 3 (Full Stack Web): blocked on FREE tier
    d3_allowed, d3_reason = SubscriptionService.check_domain_entitlement(db=db_session, user_id=601, domain_id=3)
    assert d3_allowed is False
    assert "Upgrade to Student Pro" in d3_reason

    # Practical runner execution: blocked
    run_allowed, run_reason = SubscriptionService.check_feature_entitlement(
        db=db_session, user_id=601, feature="practical_project_run"
    )
    assert run_allowed is False
    assert "requires Student Pro or an Institutional License" in run_reason

    # Verify audit log recorded both checks
    logs = db_session.query(EntitlementAccessLog).filter(EntitlementAccessLog.user_id == 601).all()
    assert len(logs) >= 3


def test_student_pro_subscription_upgrade(db_session):
    """Verify upgrade to Student Pro unlocks all 4 domains, runner execution, and credentials."""
    SubscriptionService.assign_subscription(
        db=db_session,
        user_id=601,
        tier_code="STUDENT_PRO",
        duration_days=30,
    )

    status = SubscriptionService.get_user_subscription_status(db=db_session, user_id=601)
    assert status.tier_code == "STUDENT_PRO"
    assert status.is_active is True
    assert status.accessible_domains == [1, 2, 3, 4]
    assert status.can_run_practical_projects is True
    assert status.can_issue_credentials is True

    # Domain 3 (Full Stack) is now allowed
    d3_allowed, _ = SubscriptionService.check_domain_entitlement(db=db_session, user_id=601, domain_id=3)
    assert d3_allowed is True

    # Practical runner is now allowed
    run_allowed, _ = SubscriptionService.check_feature_entitlement(
        db=db_session, user_id=601, feature="practical_project_run"
    )
    assert run_allowed is True


def test_college_license_package_seat_claim(db_session):
    """Verify institutional college package creation, seat claims, and capacity bounds."""
    pkg_req = CollegePackageCreate(
        college_id=1,
        package_code="NITT-2026-COHORT",
        name="NIT Trichy CS Cohort 2026",
        max_student_seats=2,
        max_faculty_seats=5,
        valid_duration_days=365,
    )
    pkg = SubscriptionService.create_college_package(db=db_session, payload=pkg_req)
    assert pkg.package_code == "NITT-2026-COHORT"
    assert pkg.used_student_seats == 0
    assert pkg.available_student_seats == 2

    # Student 601 claims first seat
    claimed_status = SubscriptionService.claim_college_seat(
        db=db_session,
        user_id=601,
        package_code="NITT-2026-COHORT",
    )
    assert claimed_status.tier_code == "COLLEGE_INSTITUTIONAL"
    assert claimed_status.can_run_practical_projects is True
    assert claimed_status.institutional_package_name == "NIT Trichy CS Cohort 2026"

    # Verify seat count incremented
    db_pkg = db_session.query(CollegeLicensePackage).filter_by(package_code="NITT-2026-COHORT").one()
    assert db_pkg.used_student_seats == 1

    # Student 2 claims second seat
    s2 = User(id=602, email="s2@nitt.edu", hashed_password="pw", role="student", full_name="Student 2", college_id=1)
    db_session.add(s2)
    db_session.commit()

    SubscriptionService.claim_college_seat(db=db_session, user_id=602, package_code="NITT-2026-COHORT")
    assert db_pkg.used_student_seats == 2

    # Student 3 tries to claim exhausted seat -> raises ValueError
    s3 = User(id=603, email="s3@nitt.edu", hashed_password="pw", role="student", full_name="Student 3", college_id=1)
    db_session.add(s3)
    db_session.commit()

    with pytest.raises(ValueError, match="exhausted"):
        SubscriptionService.claim_college_seat(db=db_session, user_id=603, package_code="NITT-2026-COHORT")
